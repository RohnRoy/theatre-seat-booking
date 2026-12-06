
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.theatres.models import Seat

from .models import Show, ShowSeat


@transaction.atomic
def create_show_with_seats(show):
    if show.pk:
        raise ValidationError("This service can only create new shows.")

    seats = list(
        Seat.objects.filter(theatre_id=show.theatre_id)
    )

    if not seats:
        raise ValidationError(
            "Cannot create a show because this theatre has no seats configured."
        )

    show.save()

    ShowSeat.objects.bulk_create(
        [
            ShowSeat(
                show=show,
                seat=seat,
                status=ShowSeat.Status.AVAILABLE,
            )
            for seat in seats
        ]
    )

    return show
