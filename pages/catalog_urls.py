from django.urls import path

from pages import catalog
from publications.models import Publication

app_name = "catalog"
urlpatterns = [
    path("notes/", catalog.section_feed, {"section": Publication.Section.NOTE}, name="notes"),
    path("tags/<slug:slug>/", catalog.tag_feed, name="tag"),
    path("search/", catalog.search, name="search"),
]
