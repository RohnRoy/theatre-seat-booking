from django.urls import path

from .views import (
    BookingCancelView,
    BookingCreateView,
    BookingLookupView,
)

urlpatterns = [
    path("", BookingCreateView.as_view(), name="booking-create"),
    path("lookup/", BookingLookupView.as_view(), name="booking-lookup"),
    path(
        "<str:booking_code>/cancel/",
        BookingCancelView.as_view(),
        name="booking-cancel",
    ),
]