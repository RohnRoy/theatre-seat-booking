from django.contrib import admin

from .models import Show, ShowSeat


class ShowSeatInline(admin.TabularInline):
    model = ShowSeat
    extra = 0
    readonly_fields = ("seat", "status")


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ("movie_title", "theatre", "starts_at", "created_at")
    list_filter = ("theatre", "starts_at")
    search_fields = ("movie_title", "theatre__name")
    inlines = [ShowSeatInline]


@admin.register(ShowSeat)
class ShowSeatAdmin(admin.ModelAdmin):
    list_display = ("show", "seat", "status")
    list_filter = ("status", "show__theatre")
    search_fields = ("show__movie_title", "seat__row_label")