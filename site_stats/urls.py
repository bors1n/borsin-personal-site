from django.urls import path

from .views import project_exit

app_name = "site_stats"
urlpatterns = [
    path("projects/<slug:slug>/out/<str:target>/", project_exit, name="project_exit"),
]
