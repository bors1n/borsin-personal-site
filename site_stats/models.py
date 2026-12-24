from django.db import models


class PublicationStatistics(models.Model):
    publication = models.OneToOneField(
        "publications.Publication",
        on_delete=models.CASCADE,
        related_name="statistics",
        verbose_name="Публикация",
    )
    views = models.PositiveBigIntegerField("Просмотры", default=0)
    product_clicks = models.PositiveBigIntegerField("Переходы к продукту", default=0)
    github_clicks = models.PositiveBigIntegerField("Переходы к репозиторию", default=0)

    class Meta:
        verbose_name = "статистика публикации"
        verbose_name_plural = "статистика публикаций"
        ordering = ["-views", "-pk"]

    def __str__(self) -> str:
        return str(self.publication)
