from django.contrib import admin

from .models import Seat, Theatre


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 1


@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "created_at")
    search_fields = ("name", "location")
    inlines = [SeatInline]


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ("theatre", "row_label", "seat_number")
    list_filter = ("theatre",)
    search_fields = ("theatre__name", "row_label")