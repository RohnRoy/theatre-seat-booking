
from django.db import models
from django.db.models import Q


class Show(models.Model):
    theatre = models.ForeignKey(
        "theatres.Theatre",
        on_delete=models.CASCADE,
        related_name="shows",
    )
    movie_title = models.CharField(max_length=200)
    starts_at = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]
        indexes = [
            models.Index(fields=["theatre", "starts_at"]),
        ]

    def __str__(self):
        return f"{self.movie_title} - {self.theatre.name} - {self.starts_at}"


class ShowSeat(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        BOOKED = "BOOKED", "Booked"
        HELD = "HELD", "Held"

    show = models.ForeignKey(
        Show,
        on_delete=models.CASCADE,
        related_name="show_seats",
    )
    seat = models.ForeignKey(
        "theatres.Seat",
        on_delete=models.CASCADE,
        related_name="show_seats",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

    class Meta:
        ordering = ["seat__row_label", "seat__seat_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["show", "seat"],
                name="unique_seat_per_show",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["AVAILABLE", "BOOKED", "HELD"]),
                name="valid_show_seat_status",
            ),
        ]

    def __str__(self):
        return f"{self.show.movie_title} - {self.seat} - {self.status}"
