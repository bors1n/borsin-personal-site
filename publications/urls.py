from django.urls import path

from . import views
from .models import Publication

app_name = "publications"
urlpatterns = [
    path(
        "notes/<slug:slug>/",
        views.publication_detail,
        {"section": Publication.Section.NOTE},
        name="note-detail",
    ),
    path("projects/", views.project_list, name="project-list"),
    path(
        "projects/<slug:slug>/",
        views.publication_detail,
        {"section": Publication.Section.PROJECT},
        name="project-detail",
    ),
]
