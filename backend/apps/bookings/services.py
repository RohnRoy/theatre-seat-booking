
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.shows.models import Show, ShowSeat

from .models import Booking, BookingSeat


@transaction.atomic
def create_booking(show_id, seat_ids, customer_name, phone_number):
    if not isinstance(seat_ids, (list, tuple)) or not seat_ids:
        raise ValidationError("Select at least one seat.")

    if any(
        not isinstance(seat_id, int)
        or isinstance(seat_id, bool)
        or seat_id < 1
        for seat_id in seat_ids
    ):
        raise ValidationError("Invalid seat IDs.")

    if len(seat_ids) != len(set(seat_ids)):
        raise ValidationError("Duplicate seat IDs are not allowed.")

    customer_name = customer_name.strip() if isinstance(customer_name, str) else ""
    phone_number = phone_number.strip() if isinstance(phone_number, str) else ""

    if not customer_name:
        raise ValidationError("Customer name is required.")

    if len(customer_name) > 150:
        raise ValidationError("Customer name cannot exceed 150 characters.")

    if not phone_number:
        raise ValidationError("Phone number is required.")

    if len(phone_number) > 20:
        raise ValidationError("Phone number cannot exceed 20 characters.")

    try:
        show = Show.objects.get(pk=show_id)
    except Show.DoesNotExist:
        raise ValidationError("Show not found.")
    if show.starts_at <= timezone.now():
        raise ValidationError("Bookings are closed for this show.")

    show_seats = list(
        ShowSeat.objects.select_for_update()
        .filter(show=show, seat_id__in=seat_ids)
        .order_by("seat_id")
    )

    if len(show_seats) != len(seat_ids):
        raise ValidationError(
            "One or more selected seats do not belong to this show."
        )

    unavailable_seats = [
        show_seat.seat_id
        for show_seat in show_seats
        if show_seat.status != ShowSeat.Status.AVAILABLE
    ]

    if unavailable_seats:
        raise ValidationError(
            f"These seats are not available: {unavailable_seats}"
        )

    booking = Booking.objects.create(
        show=show,
        customer_name=customer_name,
        phone_number=phone_number,
        status=Booking.Status.CONFIRMED,
    )

    BookingSeat.objects.bulk_create(
        [
            BookingSeat(
                booking=booking,
                show_seat=show_seat,
            )
            for show_seat in show_seats
        ]
    )

    ShowSeat.objects.filter(
        pk__in=[show_seat.pk for show_seat in show_seats]
    ).update(status=ShowSeat.Status.BOOKED)

    return booking



@transaction.atomic
def cancel_booking(booking_code, phone_number):
    phone_number = (
        phone_number.strip()
        if isinstance(phone_number, str)
        else ""
    )

    if not phone_number:
        raise ValidationError("Phone number is required.")

    try:
        booking = (
            Booking.objects.select_for_update()
            .filter(
                booking_code=booking_code,
                phone_number=phone_number,
            )
            .first()
        )
    except (ValueError, TypeError):
        raise ValidationError("Invalid booking code.")

    if booking is None:
        raise ValidationError("Booking not found.")

    if booking.status == Booking.Status.CANCELLED:
        raise ValidationError("This booking has already been cancelled.")

    booking_seat_ids = list(
        BookingSeat.objects.filter(booking=booking)
        .values_list("show_seat_id", flat=True)
    )

    if not booking_seat_ids:
        raise ValidationError("This booking has no seats.")

    show_seats = list(
        ShowSeat.objects.select_for_update()
        .filter(pk__in=booking_seat_ids)
        .order_by("pk")
    )

    if len(show_seats) != len(booking_seat_ids):
        raise ValidationError("Booking seat records are inconsistent.")

    if any(
        show_seat.status != ShowSeat.Status.BOOKED
        for show_seat in show_seats
    ):
        raise ValidationError(
            "One or more seats are not currently booked. "
            "Cancellation cannot be completed."
        )

    ShowSeat.objects.filter(
        pk__in=booking_seat_ids
    ).update(status=ShowSeat.Status.AVAILABLE)

    booking.status = Booking.Status.CANCELLED
    booking.cancelled_at = timezone.now()
    booking.save(update_fields=["status", "cancelled_at"])

    return booking

def get_bookings_by_phone(phone_number):
    phone_number = (
        phone_number.strip()
        if isinstance(phone_number, str)
        else ""
    )

    if not phone_number:
        raise ValidationError("Phone number is required.")

    if len(phone_number) > 20:
        raise ValidationError("Phone number cannot exceed 20 characters.")

    return (
        Booking.objects.filter(phone_number=phone_number)
        .select_related(
            "show",
            "show__theatre",
        )
        .prefetch_related(
            "booking_seats__show_seat__seat",
        )
        .order_by("-created_at")
    )