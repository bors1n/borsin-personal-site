from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from pages.feeds import publication_cards, published_publications, search_feed
from pages.seo import page_metadata
from publications.models import Publication, Tag


def section_feed(request: HttpRequest, section: str) -> HttpResponse:
    labels = {Publication.Section.NOTE: "Заметки", Publication.Section.PROJECT: "Проекты"}
    return render(
        request,
        "publications/feed.html",
        {
            "heading": labels[Publication.Section(section)],
            "cards": publication_cards(published_publications().filter(section=section)),
        },
    )


def tag_feed(request: HttpRequest, slug: str) -> HttpResponse:
    tag = get_object_or_404(
        Tag.objects.filter(
            publications__status=Publication.Status.PUBLISHED,
            publications__published_at__isnull=False,
        ).distinct(),
        slug=slug,
    )
    tagged = published_publications().filter(tags=tag)
    return render(
        request,
        "publications/feed.html",
        {
            "heading": tag.name,
            "cards": publication_cards(tagged),
            "seo": page_metadata(request, tag.name, f"Заметки и проекты по теме «{tag.name}»."),
        },
    )


def search(request: HttpRequest) -> HttpResponse:
    query = request.GET.get("q", "").strip()[:200]
    return render(
        request,
        "publications/feed.html",
        {"heading": "Поиск", "search": True, "query": query, "cards": search_feed(query)},
    )
