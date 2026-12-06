from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking
from .serializers import (
    BookingCancelSerializer,
    BookingCreateSerializer,
    BookingDetailSerializer,
)
from .services import (
    cancel_booking,
    create_booking,
    get_bookings_by_phone,
)


def validation_error_response(exc):
    messages = exc.messages

    return Response(
        {"detail": messages[0] if len(messages) == 1 else messages},
        status=status.HTTP_400_BAD_REQUEST,
    )


def get_booking_for_response(booking_id):
    return Booking.objects.select_related(
        "show",
        "show__theatre",
    ).prefetch_related(
        "booking_seats__show_seat__seat",
    ).get(pk=booking_id)


class BookingCreateView(APIView):
    def post(self, request):
        serializer = BookingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            booking = create_booking(**serializer.validated_data)
        except DjangoValidationError as exc:
            return validation_error_response(exc)

        booking = get_booking_for_response(booking.id)

        return Response(
            BookingDetailSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class BookingLookupView(APIView):
    def get(self, request):
        serializer = BookingCancelSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        try:
            bookings = get_bookings_by_phone(
                serializer.validated_data["phone_number"]
            )
        except DjangoValidationError as exc:
            return validation_error_response(exc)

        return Response(
            BookingDetailSerializer(bookings, many=True).data,
            status=status.HTTP_200_OK,
        )


class BookingCancelView(APIView):
    def post(self, request, booking_code):
        serializer = BookingCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            booking = cancel_booking(
                booking_code=booking_code,
                phone_number=serializer.validated_data["phone_number"],
            )
        except DjangoValidationError as exc:
            return validation_error_response(exc)

        booking = get_booking_for_response(booking.id)

        return Response(
            BookingDetailSerializer(booking).data,
            status=status.HTTP_200_OK,
        )