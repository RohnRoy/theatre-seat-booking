from rest_framework import serializers

from .models import Booking, BookingSeat


class BookingCreateSerializer(serializers.Serializer):
    show_id = serializers.IntegerField(min_value=1)
    seat_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        allow_empty=False,
    )
    customer_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(max_length=20)

    def validate_seat_ids(self, value):
        if len(value) != len(set(value)):
            raise serializers.ValidationError(
                "Duplicate seat IDs are not allowed."
            )
        return value


class BookingCancelSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length=20)


class BookingSeatDetailSerializer(serializers.ModelSerializer):
    seat_id = serializers.IntegerField(source="show_seat.seat_id")
    row_label = serializers.CharField(source="show_seat.seat.row_label")
    seat_number = serializers.IntegerField(
        source="show_seat.seat.seat_number"
    )

    class Meta:
        model = BookingSeat
        fields = ["seat_id", "row_label", "seat_number"]


class BookingDetailSerializer(serializers.ModelSerializer):
    show_id = serializers.IntegerField(source="show.id")
    movie_title = serializers.CharField(source="show.movie_title")
    starts_at = serializers.DateTimeField(source="show.starts_at")
    theatre_name = serializers.CharField(source="show.theatre.name")
    theatre_location = serializers.CharField(
        source="show.theatre.location"
    )
    seats = BookingSeatDetailSerializer(
        source="booking_seats",
        many=True,
        read_only=True,
    )

    class Meta:
        model = Booking
        fields = [
            "booking_code",
            "customer_name",
            "phone_number",
            "status",
            "created_at",
            "cancelled_at",
            "show_id",
            "movie_title",
            "starts_at",
            "theatre_name",
            "theatre_location",
            "seats",
        ]