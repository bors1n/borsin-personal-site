from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import TypedDict

from django.db.models import Prefetch, QuerySet

from publication_media.models import PublicationImage
from publications.models import Publication

AUTO_SIZES = ("xl", "s", "l", "s", "m", "s")


@dataclass(frozen=True)
class Card:
    publication: Publication
    size: str
    featured: bool = False


class HomeFeed(TypedDict):
    featured: Card | None
    cards: list[Card]


def published_publications() -> QuerySet[Publication]:
    return Publication.objects.published().prefetch_related(
        Prefetch(
            "images",
            queryset=PublicationImage.objects.filter(is_cover=True),
            to_attr="prefetched_covers",
        )
    )


def publication_cards(publications: Iterable[Publication]) -> list[Card]:
    return [
        Card(
            publication,
            AUTO_SIZES[index % len(AUTO_SIZES)]
            if publication.cover_size == Publication.CoverSize.AUTO
            else publication.cover_size,
        )
        for index, publication in enumerate(publications)
    ]


def home_feed() -> HomeFeed:
    published = published_publications()
    featured = published.filter(is_featured=True).first()
    remaining = published.exclude(pk=featured.pk) if featured else published
    return {
        "featured": (
            Card(
                featured,
                "xl" if featured.cover_size == Publication.CoverSize.AUTO else featured.cover_size,
                featured=True,
            )
            if featured else None
        ),
        "cards": publication_cards(remaining),
    }


def search_feed(query: str) -> list[Card]:
    if not query:
        return []
    needle = query.casefold()
    matches = (
        publication
        for publication in published_publications()
        if needle in publication.title.casefold() or needle in publication.content.casefold()
    )
    return publication_cards(matches)
