
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from django.core.exceptions import ValidationError
from django.test import TestCase

from .services import create_show_with_seats
from apps.theatres.models import Theatre, Seat
from .models import Show, ShowSeat




class CreateShowWithSeatsTests(TestCase):
    def setUp(self):
        self.theatre = Theatre.objects.create(
            name="Service Test Theatre",
            location="Kochi, Kerala",
        )

        self.seats = [
            Seat.objects.create(
                theatre=self.theatre,
                row_label="A",
                seat_number=1,
            ),
            Seat.objects.create(
                theatre=self.theatre,
                row_label="A",
                seat_number=2,
            ),
            Seat.objects.create(
                theatre=self.theatre,
                row_label="B",
                seat_number=1,
            ),
        ]

    def test_creates_show_with_all_theatre_seats(self):
        show = Show(
            theatre=self.theatre,
            movie_title="Service Test Movie",
            starts_at=timezone.now() + timedelta(days=1),
        )

        result = create_show_with_seats(show)

        self.assertEqual(result.id, show.id)
        self.assertEqual(ShowSeat.objects.filter(show=show).count(), 3)

        generated_seats = ShowSeat.objects.filter(show=show)

        self.assertSetEqual(
            set(generated_seats.values_list("seat_id", flat=True)),
            {seat.id for seat in self.seats},
        )

        self.assertFalse(
            generated_seats.exclude(
                status=ShowSeat.Status.AVAILABLE
            ).exists()
        )

    def test_rejects_show_for_theatre_without_seats(self):
        empty_theatre = Theatre.objects.create(
            name="Empty Theatre",
            location="Kochi, Kerala",
        )

        show = Show(
            theatre=empty_theatre,
            movie_title="Should Not Be Created",
            starts_at=timezone.now() + timedelta(days=1),
        )

        with self.assertRaisesMessage(
            ValidationError,
            "Cannot create a show because this theatre has no seats configured.",
        ):
            create_show_with_seats(show)

        self.assertFalse(
            Show.objects.filter(
                theatre=empty_theatre,
                movie_title="Should Not Be Created",
            ).exists()
        )

    def test_rejects_existing_show(self):
        show = Show.objects.create(
            theatre=self.theatre,
            movie_title="Existing Movie",
            starts_at=timezone.now() + timedelta(days=1),
        )

        with self.assertRaisesMessage(
            ValidationError,
            "This service can only create new shows.",
        ):
            create_show_with_seats(show)

        self.assertEqual(
            Show.objects.filter(theatre=self.theatre).count(),
            1,
        )

class ShowAPITests(APITestCase):
    def setUp(self):
        self.theatre = Theatre.objects.create(
            name="PVR Test",
            location="Kochi, Kerala",
        )

        self.other_theatre = Theatre.objects.create(
            name="INOX Test",
            location="Ernakulam, Kerala",
        )

        self.seat_a1 = Seat.objects.create(
            theatre=self.theatre,
            row_label="A",
            seat_number=1,
        )
        self.seat_a2 = Seat.objects.create(
            theatre=self.theatre,
            row_label="A",
            seat_number=2,
        )
        self.seat_b1 = Seat.objects.create(
            theatre=self.theatre,
            row_label="B",
            seat_number=1,
        )

        self.show = Show.objects.create(
            theatre=self.theatre,
            movie_title="Test Movie",
            starts_at=timezone.now() + timedelta(days=1),
        )

        self.show_seats = [
            ShowSeat.objects.create(show=self.show, seat=seat)
            for seat in [self.seat_a1, self.seat_a2, self.seat_b1]
        ]

        self.other_show = Show.objects.create(
            theatre=self.other_theatre,
            movie_title="Other Movie",
            starts_at=timezone.now() + timedelta(days=2),
        )

        self.list_url = reverse("show-list")
        self.detail_url = reverse(
            "show-detail",
            kwargs={"pk": self.show.id},
        )

    def test_list_shows_returns_seat_counts(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        show_data = next(
            item for item in response.data
            if item["id"] == self.show.id
        )

        self.assertEqual(show_data["total_seats"], 3)
        self.assertEqual(show_data["available_seats"], 3)

    def test_list_shows_filters_by_theatre(self):
        response = self.client.get(
            self.list_url,
            {"theatre_id": self.theatre.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.show.id)

    def test_list_shows_rejects_invalid_theatre_id(self):
        for invalid_id in ["abc", "0", "-1"]:
            response = self.client.get(
                self.list_url,
                {"theatre_id": invalid_id},
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST,
            )

    def test_show_detail_returns_seats_and_statuses(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["movie_title"], "Test Movie")
        self.assertEqual(len(response.data["seats"]), 3)

        first_seat = response.data["seats"][0]

        self.assertEqual(first_seat["seat_id"], self.seat_a1.id)
        self.assertEqual(first_seat["row_label"], "A")
        self.assertEqual(first_seat["seat_number"], 1)
        self.assertEqual(
            first_seat["status"],
            ShowSeat.Status.AVAILABLE,
        )

    def test_show_detail_returns_404_for_unknown_show(self):
        response = self.client.get(
            reverse("show-detail", kwargs={"pk": 99999})
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
