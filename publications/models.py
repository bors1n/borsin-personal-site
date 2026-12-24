from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db import models, transaction
from django.urls import reverse
from django.utils import timezone

from .video import validate_video_url

if TYPE_CHECKING:
    from publication_media.models import PublicationImage


class Tag(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)
    slug = models.SlugField("Адрес", max_length=80, unique=True)

    class Meta:
        verbose_name = "тег"
        verbose_name_plural = "теги"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class PublicationManager(models.Manager["Publication"]):
    def published(self) -> models.QuerySet[Publication]:
        return self.filter(
            status=Publication.Status.PUBLISHED, published_at__isnull=False
        )


class Publication(models.Model):
    class Section(models.TextChoices):
        NOTE = "note", "Заметка"
        PROJECT = "project", "Проект"

    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        PUBLISHED = "published", "Опубликовано"

    class ProjectStatus(models.TextChoices):
        IN_PROGRESS = "in_progress", "В разработке"
        ACTIVE = "active", "Активен"
        COMPLETED = "completed", "Завершён"
        ARCHIVED = "archived", "Архив"

    class CoverSize(models.TextChoices):
        AUTO = "auto", "Автоматически"
        S = "s", "S · 1×1"
        M = "m", "M · 2×1"
        L = "l", "L · 1×2"
        XL = "xl", "XL · 2×2"

    title = models.CharField("Заголовок", max_length=200)
    slug = models.SlugField("Адрес", max_length=160)
    section = models.CharField(
        "Раздел", max_length=12, choices=Section.choices, default=Section.NOTE
    )
    description = models.CharField("Краткое описание", max_length=300)
    content = models.TextField("Текст")
    video_url = models.URLField(
        "Ссылка на видео",
        max_length=500,
        blank=True,
        validators=[validate_video_url],
        help_text="YouTube, Instagram Reels, VK Видео или Rutube.",
    )
    status = models.CharField(
        "Публикация", max_length=12, choices=Status.choices, default=Status.DRAFT
    )
    published_at = models.DateTimeField(
        "Первая публикация", null=True, blank=True, editable=False
    )
    updated_at = models.DateTimeField("Обновлено", auto_now=True)
    cover_size = models.CharField(
        "Размер карточки", max_length=4, choices=CoverSize.choices, default=CoverSize.AUTO
    )
    is_featured = models.BooleanField("Избранный проект", default=False)
    tags = models.ManyToManyField(Tag, verbose_name="Теги", related_name="publications", blank=True)
    contribution = models.TextField("Личный вклад", blank=True)
    technologies = models.CharField("Технологии", max_length=400, blank=True)
    project_url = models.URLField(
        "Ссылка на продукт", blank=True, validators=[URLValidator(schemes=["http", "https"])]
    )
    github_url = models.URLField(
        "Ссылка на репозиторий", blank=True, validators=[URLValidator(schemes=["http", "https"])]
    )
    project_status = models.CharField(
        "Состояние проекта", max_length=16, choices=ProjectStatus.choices, blank=True
    )

    objects = PublicationManager()

    class Meta:
        verbose_name = "публикация"
        verbose_name_plural = "публикации"
        ordering = ["-published_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["section", "slug"], name="publication_unique_section_slug"
            ),
            models.UniqueConstraint(
                fields=["is_featured"],
                condition=models.Q(is_featured=True),
                name="one_featured_publication",
            ),
            models.CheckConstraint(
                condition=models.Q(is_featured=False)
                | models.Q(section="project", status="published", published_at__isnull=False),
                name="featured_is_published_project",
            ),
        ]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        return reverse(f"publications:{self.section}-detail", kwargs={"slug": self.slug})

    @property
    def is_published(self) -> bool:
        return self.status == self.Status.PUBLISHED and self.published_at is not None

    @property
    def cover(self) -> PublicationImage | None:
        from publication_media.models import PublicationImage

        prefetched: list[PublicationImage] | None = getattr(self, "prefetched_covers", None)
        if prefetched is not None:
            return prefetched[0] if prefetched else None
        return PublicationImage.objects.filter(publication=self, is_cover=True).first()

    def clean(self) -> None:
        super().clean()
        if not self.is_featured:
            return
        if self.section != self.Section.PROJECT:
            raise ValidationError({"is_featured": "Закрепить можно только проект."})
        if self.status != self.Status.PUBLISHED:
            if self.pk and Publication.objects.filter(pk=self.pk, is_featured=True).exists():
                self.is_featured = False
            else:
                raise ValidationError({"is_featured": "Сначала опубликуйте проект."})

    def validate_constraints(self, exclude: Any = None) -> None:
        # A new featured project replaces the current one in save().
        # A first publication gets its timestamp there as well.
        skipped_fields = {"is_featured"} if self.is_featured else set()
        super().validate_constraints(exclude=set(exclude or ()) | skipped_fields)

    def save(self, *args: Any, **kwargs: Any) -> None:
        update_fields = kwargs.get("update_fields")
        publishes = update_fields is None or "status" in update_fields
        if (
            publishes
            and self.status == self.Status.PUBLISHED
            and self.published_at is None
        ):
            self.published_at = timezone.now()
            if update_fields is not None:
                kwargs["update_fields"] = {*update_fields, "published_at"}
        if self.is_featured and self.status == self.Status.DRAFT:
            self.is_featured = False
            if update_fields is not None:
                kwargs["update_fields"] = {*kwargs["update_fields"], "is_featured"}
        writes_feature = update_fields is None or "is_featured" in update_fields
        if self.is_featured and writes_feature:
            with transaction.atomic():
                Publication.objects.filter(is_featured=True).exclude(pk=self.pk).update(is_featured=False)
                super().save(*args, **kwargs)
        else:
            super().save(*args, **kwargs)
