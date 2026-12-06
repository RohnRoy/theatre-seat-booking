
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.core.exceptions import ValidationError
from django.db import close_old_connections
from django.test import TransactionTestCase
from django.utils import timezone

from apps.bookings.models import Booking
from apps.bookings.services import (
    create_booking,
    cancel_booking,
    get_bookings_by_phone,
)
from apps.shows.models import Show, ShowSeat
from apps.shows.services import create_show_with_seats
from apps.theatres.models import Seat, Theatre


class BookingServiceTests(TransactionTestCase):

    def setUp(self):
        self.theatre = Theatre.objects.create(
            name="Test Theatre",
            location="Kochi",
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

        self.show = create_show_with_seats(
            Show(
                theatre=self.theatre,
                movie_title="Test Movie",
                starts_at=timezone.now() + timedelta(days=1),
            )
        )

        self.show_seats = list(
            ShowSeat.objects.filter(
                show=self.show
            ).order_by("id")
        )

    def test_successful_booking(self):
        seat_id = self.show_seats[0].seat_id

        booking = create_booking(
            show_id=self.show.id,
            seat_ids=[seat_id],
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )
        self.assertEqual(
            booking.booking_seats.count(),
            1,
        )

        self.show_seats[0].refresh_from_db()

        self.assertEqual(
            self.show_seats[0].status,
            ShowSeat.Status.BOOKED,
        )

    def test_unavailable_seat_rejects_entire_booking(self):
        available_seat_id = self.show_seats[0].seat_id
        unavailable_seat = self.show_seats[1]

        unavailable_seat.status = ShowSeat.Status.HELD
        unavailable_seat.save(update_fields=["status"])

        with self.assertRaises(ValidationError):
            create_booking(
                show_id=self.show.id,
                seat_ids=[
                    available_seat_id,
                    unavailable_seat.seat_id,
                ],
                customer_name="Test Customer",
                phone_number="9876543210",
            )

        self.assertEqual(Booking.objects.count(), 0)

        available_seat = ShowSeat.objects.get(
            pk=self.show_seats[0].pk
        )

        self.assertEqual(
            available_seat.status,
            ShowSeat.Status.AVAILABLE,
        )

    def test_duplicate_seat_ids_are_rejected(self):
        seat_id = self.show_seats[0].seat_id

        with self.assertRaises(ValidationError):
            create_booking(
                show_id=self.show.id,
                seat_ids=[seat_id, seat_id],
                customer_name="Test Customer",
                phone_number="9876543210",
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_cancellation_releases_seats_and_preserves_history(self):
        seat_ids = [
            self.show_seats[0].seat_id,
            self.show_seats[1].seat_id,
        ]

        booking = create_booking(
            show_id=self.show.id,
            seat_ids=seat_ids,
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        cancelled_booking = cancel_booking(
            booking_code=str(booking.booking_code),
            phone_number="9876543210",
        )

        self.assertEqual(
            cancelled_booking.status,
            Booking.Status.CANCELLED,
        )
        self.assertIsNotNone(cancelled_booking.cancelled_at)
        self.assertEqual(
            cancelled_booking.booking_seats.count(),
            2,
        )

        for show_seat in ShowSeat.objects.filter(
            show=self.show,
            seat_id__in=seat_ids,
        ):
            self.assertEqual(
                show_seat.status,
                ShowSeat.Status.AVAILABLE,
            )

    def test_already_cancelled_booking_is_rejected(self):
        seat_id = self.show_seats[0].seat_id

        booking = create_booking(
            show_id=self.show.id,
            seat_ids=[seat_id],
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        cancel_booking(
            booking_code=str(booking.booking_code),
            phone_number="9876543210",
        )

        with self.assertRaises(ValidationError):
            cancel_booking(
                booking_code=str(booking.booking_code),
                phone_number="9876543210",
            )

    def test_wrong_phone_number_cannot_cancel_booking(self):
        seat_id = self.show_seats[0].seat_id

        booking = create_booking(
            show_id=self.show.id,
            seat_ids=[seat_id],
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        with self.assertRaises(ValidationError):
            cancel_booking(
                booking_code=str(booking.booking_code),
                phone_number="9000000000",
            )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    def test_two_customers_cannot_book_the_same_seat(self):
        seat_id = self.show_seats[0].seat_id
        barrier = Barrier(2)

        def attempt_booking(customer_name, phone_number):
            close_old_connections()

            try:
                barrier.wait(timeout=10)

                create_booking(
                    show_id=self.show.id,
                    seat_ids=[seat_id],
                    customer_name=customer_name,
                    phone_number=phone_number,
                )

                return "booked"

            except ValidationError:
                return "rejected"

            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(
                    attempt_booking,
                    "Customer One",
                    "9876543210",
                ),
                executor.submit(
                    attempt_booking,
                    "Customer Two",
                    "9876500000",
                ),
            ]

            results = [
                future.result(timeout=30)
                for future in futures
            ]

        self.assertCountEqual(
            results,
            ["booked", "rejected"],
        )

        self.assertEqual(Booking.objects.count(), 1)

        self.assertEqual(
            Booking.objects.first().booking_seats.count(),
            1,
        )

        show_seat = ShowSeat.objects.get(
            show=self.show,
            seat_id=seat_id,
        )

        self.assertEqual(
            show_seat.status,
            ShowSeat.Status.BOOKED,
        )

    def test_lookup_returns_all_bookings_for_phone_number(self):
        first_booking = create_booking(
            show_id=self.show.id,
            seat_ids=[self.show_seats[0].seat_id],
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        second_booking = create_booking(
            show_id=self.show.id,
            seat_ids=[self.show_seats[1].seat_id],
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        bookings = list(
            get_bookings_by_phone("9876543210")
        )

        self.assertEqual(len(bookings), 2)

        self.assertEqual(
            {booking.id for booking in bookings},
            {first_booking.id, second_booking.id},
        )

    def test_lookup_includes_cancelled_bookings(self):
        booking = create_booking(
            show_id=self.show.id,
            seat_ids=[self.show_seats[0].seat_id],
            customer_name="Test Customer",
            phone_number="9876543210",
        )

        cancel_booking(
            booking_code=str(booking.booking_code),
            phone_number="9876543210",
        )

        bookings = get_bookings_by_phone("9876543210")

        self.assertEqual(bookings.count(), 1)

        self.assertEqual(
            bookings.first().status,
            Booking.Status.CANCELLED,
        )

    def test_lookup_returns_empty_queryset_for_unknown_phone(self):
        bookings = get_bookings_by_phone("9000000000")

        self.assertEqual(bookings.count(), 0)

    def test_lookup_rejects_empty_phone_number(self):
        with self.assertRaises(ValidationError):
            get_bookings_by_phone("   ")


from rest_framework.test import APITestCase
from django.urls import reverse


class BookingAPITests(APITestCase):

    def setUp(self):
        self.theatre = Theatre.objects.create(
            name="API Test Theatre",
            location="Kochi",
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

        self.show = create_show_with_seats(
            Show(
                theatre=self.theatre,
                movie_title="API Test Movie",
                starts_at=timezone.now() + timedelta(days=1),
            )
        )

        self.show_seats = list(
            ShowSeat.objects.filter(show=self.show).order_by("id")
        )

        self.booking_url = reverse("booking-create")
        self.lookup_url = reverse("booking-lookup")

        self.booking_data = {
            "show_id": self.show.id,
            "seat_ids": [self.show_seats[0].seat_id],
            "customer_name": "API Customer",
            "phone_number": "9876543210",
        }

    def test_create_booking_success(self):
        response = self.client.post(
            self.booking_url,
            self.booking_data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "CONFIRMED")
        self.assertEqual(len(response.data["seats"]), 1)
        self.assertEqual(Booking.objects.count(), 1)

        self.show_seats[0].refresh_from_db()
        self.assertEqual(
            self.show_seats[0].status,
            ShowSeat.Status.BOOKED,
        )

    def test_create_booking_rejects_unavailable_seat(self):
        self.show_seats[1].status = ShowSeat.Status.HELD
        self.show_seats[1].save(update_fields=["status"])

        data = {
            **self.booking_data,
            "seat_ids": [
                self.show_seats[0].seat_id,
                self.show_seats[1].seat_id,
            ],
        }

        response = self.client.post(
            self.booking_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

        self.show_seats[0].refresh_from_db()
        self.assertEqual(
            self.show_seats[0].status,
            ShowSeat.Status.AVAILABLE,
        )

    def test_lookup_bookings_by_phone_number(self):
        create_booking(**self.booking_data)

        response = self.client.get(
            self.lookup_url,
            {"phone_number": "9876543210"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["customer_name"],
            "API Customer",
        )

    def test_lookup_requires_phone_number(self):
        response = self.client.get(self.lookup_url)

        self.assertEqual(response.status_code, 400)

    def test_cancel_booking_success(self):
        booking = create_booking(**self.booking_data)

        cancel_url = reverse(
            "booking-cancel",
            kwargs={"booking_code": str(booking.booking_code)},
        )

        response = self.client.post(
            cancel_url,
            {"phone_number": "9876543210"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "CANCELLED")

        self.show_seats[0].refresh_from_db()
        self.assertEqual(
            self.show_seats[0].status,
            ShowSeat.Status.AVAILABLE,
        )

    def test_wrong_phone_number_cannot_cancel_booking(self):
        booking = create_booking(**self.booking_data)

        cancel_url = reverse(
            "booking-cancel",
            kwargs={"booking_code": str(booking.booking_code)},
        )

        response = self.client.post(
            cancel_url,
            {"phone_number": "9000000000"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        booking.refresh_from_db()
        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    def test_malformed_booking_code_is_rejected(self):
        cancel_url = reverse(
            "booking-cancel",
            kwargs={"booking_code": "invalid-booking-code"},
        )

        response = self.client.post(
            cancel_url,
            {"phone_number": "9876543210"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
    def test_create_booking_rejects_past_show(self):
        self.show.starts_at = timezone.now() - timedelta(minutes=1)
        self.show.save(update_fields=["starts_at"])

        response = self.client.post(
            self.booking_url,
            self.booking_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

        self.show_seats[0].refresh_from_db()
        self.assertEqual(
            self.show_seats[0].status,
            ShowSeat.Status.AVAILABLE,
        )
