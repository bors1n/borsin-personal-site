from typing import TYPE_CHECKING

from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest

from publication_media.models import PublicationImage

if TYPE_CHECKING:
    ImageAdminBase = admin.ModelAdmin[PublicationImage]
else:
    ImageAdminBase = admin.ModelAdmin


@admin.register(PublicationImage)
class PublicationImageAdmin(ImageAdminBase):
    fields = ("publication", "alt", "is_cover")
    readonly_fields = ("publication", "is_cover")
    list_display = ("publication", "alt", "is_cover")
    list_filter = ("is_cover",)
    search_fields = ("publication__title", "alt")
    actions = ("clear_cover",)

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    @admin.action(description="Снять отметку обложки", permissions=["change"])
    def clear_cover(
        self, request: HttpRequest, queryset: QuerySet[PublicationImage]
    ) -> None:
        count = queryset.filter(is_cover=True).update(is_cover=False)
        self.message_user(request, f"Снято обложек: {count}.")
