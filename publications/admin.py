from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.urls import URLPattern, path, reverse

from .editor import MarkdownEditorAdmin
from .models import Publication, Tag
from .views import render_publication

if TYPE_CHECKING:
    TagAdminBase = admin.ModelAdmin[Tag]
else:
    TagAdminBase = admin.ModelAdmin


@admin.register(Publication)
class PublicationAdmin(MarkdownEditorAdmin):
    change_form_template = "admin/publications/publication/change_form.html"
    fieldsets = (
        (None, {"fields": ("title", "section", "slug", "description", "content", "video_url", "tags")}),
        ("Публикация", {"fields": ("status", "cover_size", "is_featured", "published_at", "updated_at")}),
        (
            "Сведения о проекте",
            {
                "fields": (
                    "contribution", "technologies", "project_url", "github_url", "project_status"
                ),
                "description": "Для материалов в разделе «Проекты».",
            },
        ),
    )
    list_display = ("title", "section", "status", "is_featured", "published_at", "updated_at")
    list_filter = ("section", "status", "tags")
    filter_horizontal = ("tags",)
    search_fields = ("title", "description")
    readonly_fields = ("published_at", "updated_at")

    def get_readonly_fields(
        self, request: HttpRequest, obj: Publication | None = None
    ) -> tuple[str, ...]:
        fields = self.readonly_fields
        if obj is not None and obj.published_at is not None:
            return (*fields, "slug", "section")
        return fields

    def get_urls(self) -> list[URLPattern]:
        return [
            path(
                "<int:pk>/preview/",
                self.admin_site.admin_view(self.preview),
                name="publications_publication_preview",
            ),
            *super().get_urls(),
        ]

    def view_on_site(self, obj: Publication) -> str | None:
        if obj.is_published:
            return obj.get_absolute_url()
        return None

    def change_view(
        self,
        request: HttpRequest,
        object_id: str,
        form_url: str = "",
        extra_context: dict[str, Any] | None = None,
    ) -> HttpResponse:
        publication = self.get_object(request, object_id)
        context = dict(extra_context or {})
        if publication is not None and self.has_view_or_change_permission(request, publication):
            context["preview_url"] = reverse(
                "admin:publications_publication_preview", args=[publication.pk]
            )
            context["image_upload_url"] = reverse("publication_media:upload", args=[publication.pk])
        return super().change_view(request, object_id, form_url, context)

    def preview(self, request: HttpRequest, pk: int) -> HttpResponse:
        publication = self.get_object(request, str(pk))
        if publication is None:
            raise Http404
        if not self.has_view_or_change_permission(request, publication):
            raise PermissionDenied
        return render_publication(request, publication, is_preview=True)


@admin.register(Tag)
class TagAdmin(TagAdminBase):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")
