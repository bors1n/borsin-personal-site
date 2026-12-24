from django.urls import path

from publications.image_views import publication_image, upload_publication_image

app_name = "publication_media"
urlpatterns = [
    path("media/publications/<uuid:pk>/<str:size>/", publication_image, name="image"),
    path(
        "editor/publications/<int:pk>/images/",
        upload_publication_image,
        name="upload",
    ),
]
