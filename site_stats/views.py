from urllib.parse import urlsplit

from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from publications.models import Publication

from .recording import Counter, increment


@never_cache
@require_safe
def project_exit(request: HttpRequest, slug: str, target: str) -> HttpResponse:
    project = get_object_or_404(
        Publication.objects.published(), section=Publication.Section.PROJECT, slug=slug
    )
    counter: Counter
    if target == "product":
        address = project.project_url
        counter = "product_clicks"
    elif target == "github":
        address = project.github_url
        counter = "github_clicks"
    else:
        raise Http404

    try:
        parsed = urlsplit(address)
    except ValueError as error:
        raise Http404 from error
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise Http404

    if request.method == "GET":
        increment(project, counter)
    return redirect(address)
