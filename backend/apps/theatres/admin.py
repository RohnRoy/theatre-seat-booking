from django.contrib import admin

from apps.shows.models import Show
from .models import Seat, Theatre


def theatre_has_shows(theatre):
    return Show.objects.filter(theatre=theatre).exists()


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 1

    def has_add_permission(self, request, obj=None):
        if obj and theatre_has_shows(obj):
            return False
        return super().has_add_permission(request, obj)

    def has_change_permission(self, request, obj=None):
        if obj and theatre_has_shows(obj):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and theatre_has_shows(obj):
            return False
        return super().has_delete_permission(request, obj)


@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "created_at")
    search_fields = ("name", "location")
    inlines = [SeatInline]

    def has_delete_permission(self, request, obj=None):
        if obj and theatre_has_shows(obj):
            return False
        return super().has_delete_permission(request, obj)

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ("theatre", "row_label", "seat_number")
    list_filter = ("theatre",)

    def has_add_permission(self, request):
        theatres_with_shows = Show.objects.values_list(
            "theatre_id", flat=True
        )
        available_theatres_exist = Theatre.objects.exclude(
            id__in=theatres_with_shows
        ).exists()

        return available_theatres_exist and super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        if obj and theatre_has_shows(obj.theatre):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and theatre_has_shows(obj.theatre):
            return False
        return super().has_delete_permission(request, obj)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "theatre":
            theatres_with_shows = Show.objects.values_list(
                "theatre_id", flat=True
            )
            kwargs["queryset"] = Theatre.objects.exclude(
                id__in=theatres_with_shows
            )

        return super().formfield_for_foreignkey(
            db_field, request, **kwargs
        )

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions
