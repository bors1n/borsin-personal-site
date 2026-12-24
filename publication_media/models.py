from uuid import uuid4

from django.db import models
from django.urls import reverse

from publications.models import Publication


class PublicationImage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    publication = models.ForeignKey(
        Publication, on_delete=models.CASCADE, related_name="images"
    )
    alt = models.CharField(max_length=200, blank=True)
    is_cover = models.BooleanField(default=False)
    original = models.FileField()
    small = models.FileField()
    large = models.FileField()
    small_width = models.PositiveIntegerField()
    large_width = models.PositiveIntegerField()

    class Meta:
        verbose_name = "изображение публикации"
        verbose_name_plural = "изображения публикаций"
        constraints = [
            models.UniqueConstraint(
                fields=["publication"],
                condition=models.Q(is_cover=True),
                name="one_cover_per_publication",
            )
        ]

    def get_absolute_url(self) -> str:
        return reverse("publication_media:image", args=[self.pk, "large"])

    def __str__(self) -> str:
        return self.alt or self.publication.title

    @property
    def small_url(self) -> str:
        return reverse("publication_media:image", args=[self.pk, "small"])

    @property
    def srcset(self) -> str:
        if self.small_width == self.large_width:
            return f"{self.get_absolute_url()} {self.large_width}w"
        return f"{self.small_url} {self.small_width}w, {self.get_absolute_url()} {self.large_width}w"
