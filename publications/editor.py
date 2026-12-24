from __future__ import annotations

from typing import TYPE_CHECKING

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse, HttpResponseNotAllowed, JsonResponse
from django.urls import URLPattern, path

from publications.markup import render_markdown
from publications.models import Publication

if TYPE_CHECKING:
    MarkdownEditorAdminBase = admin.ModelAdmin[Publication]
else:
    MarkdownEditorAdminBase = admin.ModelAdmin


class MarkdownEditorAdmin(MarkdownEditorAdminBase):
    def get_urls(self) -> list[URLPattern]:
        return [
            path(
                "render-markdown/",
                self.admin_site.admin_view(self.render_editor_markdown),
                name="publications_render_markdown",
            ),
            *super().get_urls(),
        ]

    def render_editor_markdown(self, request: HttpRequest) -> HttpResponse:
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        if not (self.has_add_permission(request) or self.has_change_permission(request)):
            raise PermissionDenied
        return JsonResponse({"html": render_markdown(request.POST.get("content", ""))})
