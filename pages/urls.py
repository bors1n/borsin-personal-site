from django.urls import path

from .views import about, cv, cv_download, home

urlpatterns = [
    path("", home, name="home"),
    path("about/", about, name="about"),
    path("cv/", cv, name="cv"),
    path("cv/download/", cv_download, name="cv_download"),
]
