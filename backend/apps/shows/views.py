from django.db.models import Count, Q

from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView

from .models import Show
from .serializers import ShowDetailSerializer, ShowListSerializer


class ShowListView(ListAPIView):
    serializer_class = ShowListSerializer

    def get_queryset(self):
        queryset = Show.objects.select_related("theatre").annotate(
            total_seats=Count("show_seats"),
            available_seats=Count(
                "show_seats",
                filter=Q(show_seats__status="AVAILABLE"),
            ),
        )

        theatre_id = self.request.query_params.get("theatre_id")

        if theatre_id is not None:
            if not theatre_id.isdigit() or int(theatre_id) < 1:
                raise ValidationError({
                    "theatre_id": "Must be a positive integer."
                })

            queryset = queryset.filter(theatre_id=int(theatre_id))

        return queryset


class ShowDetailView(RetrieveAPIView):
    serializer_class = ShowDetailSerializer

    queryset = Show.objects.select_related(
        "theatre"
    ).prefetch_related(
        "show_seats__seat"
    )