from django.contrib import admin

from .models import Booking, BookingSeat


class BookingSeatInline(admin.TabularInline):
    model = BookingSeat
    extra = 0
    readonly_fields = ("show_seat",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "booking_code",
        "customer_name",
        "phone_number",
        "show",
        "status",
        "created_at",
    )
    list_filter = ("status", "show__theatre")
    search_fields = ("booking_code", "customer_name", "phone_number")
    readonly_fields = ("booking_code", "created_at", "cancelled_at")
    inlines = [BookingSeatInline]