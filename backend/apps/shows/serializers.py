from rest_framework import serializers

from apps.theatres.models import Theatre
from .models import Show, ShowSeat


class ShowTheatreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Theatre
        fields = ["id", "name", "location"]


class ShowListSerializer(serializers.ModelSerializer):
    theatre_name = serializers.CharField(source="theatre.name", read_only=True)
    theatre_location = serializers.CharField(source="theatre.location", read_only=True)
    total_seats = serializers.IntegerField(read_only=True)
    available_seats = serializers.IntegerField(read_only=True)

    class Meta:
        model = Show
        fields = [
            "id",
            "movie_title",
            "starts_at",
            "theatre",
            "theatre_name",
            "theatre_location",
            "total_seats",
            "available_seats",
        ]


class ShowSeatSerializer(serializers.ModelSerializer):
    show_seat_id = serializers.IntegerField(source="id", read_only=True)
    seat_id = serializers.IntegerField(source="seat.id", read_only=True)
    row_label = serializers.CharField(source="seat.row_label", read_only=True)
    seat_number = serializers.IntegerField(source="seat.seat_number", read_only=True)

    class Meta:
        model = ShowSeat
        fields = [
            "show_seat_id",
            "seat_id",
            "row_label",
            "seat_number",
            "status",
        ]


class ShowDetailSerializer(serializers.ModelSerializer):
    theatre = ShowTheatreSerializer(read_only=True)
    seats = ShowSeatSerializer(source="show_seats", many=True, read_only=True)

    class Meta:
        model = Show
        fields = [
            "id",
            "movie_title",
            "starts_at",
            "theatre",
            "seats",
        ]