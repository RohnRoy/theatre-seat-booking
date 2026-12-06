
from django.contrib import admin

from .models import Show, ShowSeat
from .services import create_show_with_seats


class ShowSeatInline(admin.TabularInline):
    model = ShowSeat
    extra = 0
    can_delete = False
    readonly_fields = ("seat", "status")


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ("movie_title", "theatre", "starts_at", "created_at")
    list_filter = ("theatre", "starts_at")
    search_fields = ("movie_title", "theatre__name")
    inlines = [ShowSeatInline]

    def save_model(self, request, obj, form, change):
        if change:
            super().save_model(request, obj, form, change)
        else:
            create_show_with_seats(obj)

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ("theatre",)
        return ()


@admin.register(ShowSeat)
class ShowSeatAdmin(admin.ModelAdmin):
    list_display = ("show", "seat", "status")
    list_filter = ("status", "show__theatre")
    search_fields = ("show__movie_title", "seat__row_label")
    readonly_fields = ("show", "seat", "status")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
