from django.db.models import Count
from django.shortcuts import get_object_or_404

from rest_framework.generics import ListAPIView, RetrieveAPIView

from .models import Theatre
from .serializers import TheatreDetailSerializer, TheatreListSerializer


class TheatreListView(ListAPIView):
    serializer_class = TheatreListSerializer

    def get_queryset(self):
        return Theatre.objects.annotate(seat_count=Count("seats"))


class TheatreDetailView(RetrieveAPIView):
    serializer_class = TheatreDetailSerializer
    queryset = Theatre.objects.prefetch_related("seats")