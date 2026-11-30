from django.urls import path
from . import views

urlpatterns = [
    path("", views.incident_list_view, name="incident_list"),
    path("new/", views.incident_create_view, name="incident_create"),
    path("<int:pk>/", views.incident_detail_view, name="incident_detail"),
    path("<int:pk>/edit/", views.incident_update_view, name="incident_update"),
    path("<int:pk>/delete/", views.incident_delete_view, name="incident_delete"),
]