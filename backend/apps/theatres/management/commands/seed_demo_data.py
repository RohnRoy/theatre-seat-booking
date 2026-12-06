
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.shows.models import Show
from apps.shows.services import create_show_with_seats
from apps.theatres.models import Seat, Theatre


DEMO_THEATRES = [
    {
        "name": "PVR Cinemas",
        "location": "Lulu Mall, Kochi, Kerala",
        "rows": ["A", "B", "C", "D", "E"],
        "seats_per_row": 8,
        "movie_title": "Demo Movie One",
    },
    {
        "name": "INOX",
        "location": "Centre Square Mall, Ernakulam, Kerala",
        "rows": ["A", "B", "C", "D"],
        "seats_per_row": 6,
        "movie_title": "Demo Movie Two",
    },
]


class Command(BaseCommand):
    help = "Create demo theatres, seats, and upcoming shows."

    @transaction.atomic
    def handle(self, *args, **options):
        for theatre_data in DEMO_THEATRES:
            theatre, theatre_created = Theatre.objects.get_or_create(
                name=theatre_data["name"],
                defaults={
                    "location": theatre_data["location"],
                },
            )

            seats_created = 0

            for row_label in theatre_data["rows"]:
                for seat_number in range(
                    1, theatre_data["seats_per_row"] + 1
                ):
                    _, created = Seat.objects.get_or_create(
                        theatre=theatre,
                        row_label=row_label,
                        seat_number=seat_number,
                    )

                    if created:
                        seats_created += 1

            show = Show.objects.filter(
                theatre=theatre,
                movie_title=theatre_data["movie_title"],
            ).first()

            show_created = show is None

            if show_created:
                show = Show(
                    theatre=theatre,
                    movie_title=theatre_data["movie_title"],
                    starts_at=timezone.now() + timedelta(days=1),
                )
                create_show_with_seats(show)

            theatre_status = "created" if theatre_created else "existing"
            show_status = "created" if show_created else "existing"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{theatre.name}: {theatre_status}, "
                    f"{seats_created} seats added, "
                    f"show {show_status}."
                )
            )

        self.stdout.write(
            self.style.SUCCESS("Demo data seeding completed.")
        )
