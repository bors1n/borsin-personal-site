import csv
from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.urls import URLPattern, path

from publications.models import Publication

from .models import PublicationStatistics

if TYPE_CHECKING:
    StatisticsAdminBase = admin.ModelAdmin[PublicationStatistics]
else:
    StatisticsAdminBase = admin.ModelAdmin


@admin.register(PublicationStatistics)
class PublicationStatisticsAdmin(StatisticsAdminBase):
    change_list_template = "admin/site_stats/publicationstatistics/change_list.html"
    list_display = ("publication", "views", "product_clicks", "github_clicks")
    list_display_links = None
    list_select_related = ("publication",)

    def get_queryset(self, request: HttpRequest) -> QuerySet[PublicationStatistics]:
        return super().get_queryset(request).filter(
            publication__status=Publication.Status.PUBLISHED,
            publication__published_at__isnull=False,
        )

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: PublicationStatistics | None = None
    ) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: PublicationStatistics | None = None
    ) -> bool:
        return False

    def changelist_view(
        self, request: HttpRequest, extra_context: dict[str, Any] | None = None
    ) -> HttpResponse:
        if not self.has_view_permission(request):
            raise PermissionDenied
        return super().changelist_view(
            request,
            {
                **(extra_context or {}),
                "published_count": Publication.objects.published().count(),
            },
        )

    def get_urls(self) -> list[URLPattern]:
        return [
            path(
                "export/",
                self.admin_site.admin_view(self.export),
                name="site_stats_publicationstatistics_export",
            ),
            *super().get_urls(),
        ]

    def export(self, request: HttpRequest) -> HttpResponse:
        if not self.has_view_permission(request):
            raise PermissionDenied

        response = HttpResponse("\ufeff", content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="publication-statistics.csv"'
        writer = csv.writer(response)
        writer.writerow((
            "Публикация", "Раздел", "Адрес", "Просмотры",
            "Переходы к продукту", "Переходы к репозиторию",
        ))
        for row in self.get_queryset(request).select_related("publication").iterator():
            publication = row.publication
            writer.writerow((
                csv_title(publication.title),
                publication.get_section_display(),
                publication.get_absolute_url(),
                row.views,
                row.product_clicks,
                row.github_clicks,
            ))
        return response


def csv_title(title: str) -> str:
    if title.lstrip().startswith(("=", "+", "-", "@")) or title.startswith(("\t", "\r", "\n")):
        return f"'{title}"
    return title
