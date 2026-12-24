from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from pages.seo import publication_metadata
from site_stats.recording import increment

from .models import Publication


def render_publication(
    request: HttpRequest, publication: Publication, *, is_preview: bool = False
) -> HttpResponse:
    return render(
        request,
        "publications/detail.html",
        {
            "publication": publication,
            "is_preview": is_preview,
            "seo": publication_metadata(request, publication, is_preview=is_preview),
        },
    )


def publication_detail(
    request: HttpRequest, slug: str, section: Publication.Section
) -> HttpResponse:
    publication = get_object_or_404(
        Publication.objects.published(), section=section, slug=slug
    )
    response = render_publication(request, publication)
    if request.method == "GET" and response.status_code == 200:
        increment(publication, "views")
    return response


def project_list(request: HttpRequest) -> HttpResponse:
    from pages.catalog import section_feed

    return section_feed(request, Publication.Section.PROJECT)
