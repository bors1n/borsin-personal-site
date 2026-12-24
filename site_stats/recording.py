from typing import Literal

from django.db.models import F

from publications.models import Publication

from .models import PublicationStatistics

Counter = Literal["views", "product_clicks", "github_clicks"]


def increment(publication: Publication, counter: Counter) -> None:
    record, _ = PublicationStatistics.objects.get_or_create(publication=publication)
    PublicationStatistics.objects.filter(pk=record.pk).update(
        **{counter: F(counter) + 1}
    )
