from uuid import UUID

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import FileResponse, Http404, HttpRequest, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from publication_media.models import PublicationImage
from publications.images import IMAGE_WIDTHS, add_image
from publications.models import Publication


@never_cache
@require_safe
def publication_image(request: HttpRequest, pk: UUID, size: str) -> FileResponse:
    if size not in IMAGE_WIDTHS:
        raise Http404
    image = get_object_or_404(PublicationImage.objects.select_related("publication"), pk=pk)
    can_preview = isinstance(request.user, User) and request.user.is_staff and (
        request.user.has_perm("publications.view_publication")
        or request.user.has_perm("publications.change_publication")
    )
    is_attached = image.is_cover or any(
        path in image.publication.content for path in (image.get_absolute_url(), image.small_url)
    )
    is_public = image.publication.is_published and is_attached
    if not is_public and not can_preview:
        raise Http404
    image_file = image.small if size == "small" else image.large
    try:
        return FileResponse(image_file.open("rb"), content_type="image/webp")
    except FileNotFoundError as error:
        raise Http404 from error


@staff_member_required
@never_cache
@require_POST
def upload_publication_image(request: HttpRequest, pk: int) -> JsonResponse:
    if not isinstance(request.user, User) or not request.user.has_perm(
        "publications.change_publication"
    ):
        raise PermissionDenied
    publication = get_object_or_404(Publication, pk=pk)
    upload = request.FILES.get("image")
    if upload is None:
        return JsonResponse({"error": "Выберите изображение."}, status=400)
    try:
        image = add_image(
            publication,
            upload,
            request.POST.get("alt", "").strip(),
            is_cover=request.POST.get("cover") == "1",
        )
    except ValidationError as error:
        return JsonResponse({"error": error.messages[0]}, status=400)
    return JsonResponse({"url": image.get_absolute_url(), "alt": image.alt}, status=201)
