from django.urls import path

from .views import ShowDetailView, ShowListView

urlpatterns = [
    path("", ShowListView.as_view(), name="show-list"),
    path("<int:pk>/", ShowDetailView.as_view(), name="show-detail"),
]