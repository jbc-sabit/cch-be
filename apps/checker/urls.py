from django.urls import path
from . import views

app_name = "checker"

urlpatterns = [
    path("extract/", views.extract, name="extract"),
]
