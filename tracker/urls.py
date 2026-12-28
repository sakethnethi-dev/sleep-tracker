from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("delete/<int:log_id>/", views.delete_log, name="delete_log"),
]
