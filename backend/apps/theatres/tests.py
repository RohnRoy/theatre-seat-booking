from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from apps.shows.models import Show, ShowSeat
from .models import Theatre, Seat


class TheatreAPITests(APITestCase):
    def setUp(self):
        self.theatre = Theatre.objects.create(
            name="PVR Test",
            location="Kochi, Kerala",
        )

        Seat.objects.create(
            theatre=self.theatre,
            row_label="A",
            seat_number=1,
        )
        Seat.objects.create(
            theatre=self.theatre,
            row_label="A",
            seat_number=2,
        )
        Seat.objects.create(
            theatre=self.theatre,
            row_label="B",
            seat_number=1,
        )

        self.list_url = reverse("theatre-list")
        self.detail_url = reverse(
            "theatre-detail",
            kwargs={"pk": self.theatre.id},
        )

    def test_list_theatres_returns_seat_count(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "PVR Test")
        self.assertEqual(response.data[0]["seat_count"], 3)

    def test_theatre_detail_returns_configured_seats(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "PVR Test")
        self.assertEqual(len(response.data["seats"]), 3)

        returned_seats = [
            (seat["row_label"], seat["seat_number"])
            for seat in response.data["seats"]
        ]

        self.assertEqual(
            returned_seats,
            [("A", 1), ("A", 2), ("B", 1)],
        )

    def test_unknown_theatre_returns_404(self):
        response = self.client.get(
            reverse("theatre-detail", kwargs={"pk": 99999})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class SeedDemoDataCommandTests(TestCase):
    def test_seed_command_creates_two_theatres_and_their_shows(self):
        call_command("seed_demo_data", stdout=StringIO())

        self.assertEqual(Theatre.objects.count(), 2)
        self.assertEqual(Show.objects.count(), 2)

        pvr = Theatre.objects.get(name="PVR Cinemas")
        inox = Theatre.objects.get(name="INOX")

        self.assertEqual(pvr.seats.count(), 40)
        self.assertEqual(inox.seats.count(), 24)

        pvr_show = Show.objects.get(theatre=pvr)
        inox_show = Show.objects.get(theatre=inox)

        self.assertEqual(pvr_show.show_seats.count(), 40)
        self.assertEqual(inox_show.show_seats.count(), 24)

        self.assertEqual(
            pvr_show.show_seats.filter(
                status=ShowSeat.Status.AVAILABLE
            ).count(),
            40,
        )

        self.assertEqual(
            inox_show.show_seats.filter(
                status=ShowSeat.Status.AVAILABLE
            ).count(),
            24,
        )

    def test_running_seed_command_twice_does_not_create_duplicates(self):
        call_command("seed_demo_data", stdout=StringIO())
        call_command("seed_demo_data", stdout=StringIO())

        self.assertEqual(Theatre.objects.count(), 2)
        self.assertEqual(Seat.objects.count(), 64)
        self.assertEqual(Show.objects.count(), 2)
        self.assertEqual(ShowSeat.objects.count(), 64)
