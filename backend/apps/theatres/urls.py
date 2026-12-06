from django.urls import path

from .views import TheatreDetailView, TheatreListView

urlpatterns = [
    path("", TheatreListView.as_view(), name="theatre-list"),
    path("<int:pk>/", TheatreDetailView.as_view(), name="theatre-detail"),
]