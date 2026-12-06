from rest_framework import serializers

from .models import Seat, Theatre


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ["id", "row_label", "seat_number"]


class TheatreListSerializer(serializers.ModelSerializer):
    seat_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Theatre
        fields = ["id", "name", "location", "seat_count"]


class TheatreDetailSerializer(serializers.ModelSerializer):
    seats = SeatSerializer(many=True, read_only=True)

    class Meta:
        model = Theatre
        fields = ["id", "name", "location", "seats"]