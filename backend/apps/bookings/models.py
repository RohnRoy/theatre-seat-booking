
import uuid

from django.core.exceptions import ValidationError
from django.db import models


class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"

    booking_code = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    show = models.ForeignKey(
        "shows.Show",
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    customer_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=20, db_index=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["phone_number", "status"]),
        ]

    def __str__(self):
        return f"{self.booking_code} - {self.customer_name}"


class BookingSeat(models.Model):
    booking = models.ForeignKey(
        Booking,
        on_delete=models.PROTECT,
        related_name="booking_seats",
    )
    show_seat = models.ForeignKey(
        "shows.ShowSeat",
        on_delete=models.PROTECT,
        related_name="booking_history",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["booking", "show_seat"],
                name="unique_seat_per_booking",
            ),
        ]

    def clean(self):
        if (
            self.booking_id
            and self.show_seat_id
            and self.booking.show_id != self.show_seat.show_id
        ):
            raise ValidationError(
                "The selected seat does not belong to this booking's show."
            )

    def __str__(self):
        return f"{self.booking.booking_code} - {self.show_seat.seat}"
