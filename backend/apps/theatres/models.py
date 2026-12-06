
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Theatre(models.Model):
    name = models.CharField(max_length=150, unique=True)
    location = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Seat(models.Model):
    theatre = models.ForeignKey(
        Theatre,
        on_delete=models.CASCADE,
        related_name="seats",
    )
    row_label = models.CharField(max_length=5)
    seat_number = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        ordering = ["row_label", "seat_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["theatre", "row_label", "seat_number"],
                name="unique_seat_per_theatre",
            ),
            models.CheckConstraint(
                condition=Q(seat_number__gte=1),
                name="seat_number_at_least_one",
            ),
        ]

    def __str__(self):
        return f"{self.theatre.name} - {self.row_label}{self.seat_number}"
