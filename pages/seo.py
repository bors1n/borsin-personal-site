from collections.abc import Callable
from dataclasses import dataclass

from django.conf import settings
from django.contrib.staticfiles.storage import staticfiles_storage
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_safe

from publications.models import Publication, Tag

SITE_NAME = "БОРСИН."
STATIC_PAGES = {
    "home": ("Александр Борсин", "Заметки и проекты об аналитике данных, ИИ и разработке."),
    "catalog:notes": ("Заметки", "Заметки Александра Борсина об аналитике данных, ИИ и обучении."),
    "publications:project-list": ("Проекты", "Собственные проекты Александра Борсина."),
    "about": ("Обо мне", "Профессиональный путь и интересы аналитика данных Александра Борсина."),
    "cv": ("Резюме", "Опыт, образование и компетенции аналитика данных Александра Борсина."),
}
INDEXABLE_ROUTES = {
    *STATIC_PAGES,
    "catalog:tag",
    "publications:note-detail",
    "publications:project-detail",
}


@dataclass(frozen=True)
class Metadata:
    title: str = ""
    description: str = ""
    canonical: str = ""
    image: str = ""
    kind: str = "website"
    noindex: bool = True


def absolute_url(request: HttpRequest, path: str) -> str:
    if settings.SITE_URL:
        return f"{settings.SITE_URL}{path}"
    return request.build_absolute_uri(path)


def view_name(request: HttpRequest) -> str:
    return request.resolver_match.view_name if request.resolver_match else ""


def page_metadata(
    request: HttpRequest,
    title: str,
    description: str,
    *,
    image_path: str = "",
    article: bool = False,
) -> Metadata:
    path = request.get_full_path().split("?", 1)[0]
    return Metadata(
        title=f"{title} — {SITE_NAME}",
        description=description,
        canonical=absolute_url(request, path),
        image=absolute_url(request, image_path or staticfiles_storage.url("site/social.png")),
        kind="article" if article else "website",
        noindex=not settings.SITE_INDEXABLE or view_name(request) not in INDEXABLE_ROUTES,
    )


def seo_context(request: HttpRequest) -> dict[str, Metadata]:
    route = view_name(request)
    if route in STATIC_PAGES:
        return {"seo": page_metadata(request, *STATIC_PAGES[route])}
    if route == "catalog:search":
        return {"seo": page_metadata(request, "Поиск", "Поиск по заметкам и проектам.")}
    return {"seo": Metadata()}


def publication_metadata(
    request: HttpRequest, publication: Publication, *, is_preview: bool
) -> Metadata:
    if is_preview:
        return Metadata()
    cover = publication.cover
    return page_metadata(
        request,
        publication.title,
        publication.description,
        image_path=cover.get_absolute_url() if cover else "",
        article=True,
    )


def index_control(get_response: Callable[[HttpRequest], HttpResponse]) -> Callable[[HttpRequest], HttpResponse]:
    def apply(request: HttpRequest) -> HttpResponse:
        response = get_response(request)
        if (
            not settings.SITE_INDEXABLE
            or response.status_code != 200
            or view_name(request) not in INDEXABLE_ROUTES
        ):
            response.headers["X-Robots-Tag"] = "noindex"
        return response

    return apply


@require_safe
def robots_txt(request: HttpRequest) -> HttpResponse:
    rules = "User-agent: *\n"
    if settings.SITE_INDEXABLE:
        sitemap = absolute_url(request, reverse("sitemap"))
        rules += f"Disallow: /admin/\nDisallow: /search/\nSitemap: {sitemap}\n"
    else:
        rules += "Disallow: /\n"
    return HttpResponse(rules, content_type="text/plain; charset=utf-8")


@require_safe
def sitemap_xml(request: HttpRequest) -> HttpResponse:
    if not settings.SITE_INDEXABLE:
        raise Http404

    pages: list[tuple[str, str | None]] = [(reverse(name), None) for name in STATIC_PAGES]
    tags = Tag.objects.filter(
        publications__status=Publication.Status.PUBLISHED,
        publications__published_at__isnull=False,
    ).distinct()
    pages.extend((reverse("catalog:tag", args=[tag.slug]), None) for tag in tags)
    pages.extend(
        (publication.get_absolute_url(), publication.updated_at.isoformat())
        for publication in Publication.objects.published()
    )
    return render(
        request,
        "sitemap.xml",
        {"locations": [(absolute_url(request, path), lastmod) for path, lastmod in pages]},
        content_type="application/xml; charset=utf-8",
    )
