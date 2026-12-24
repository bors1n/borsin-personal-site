from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import FileResponse
from django.test import Client, TestCase
from django.urls import reverse
from PIL import Image

from publications.models import Publication


def image_upload() -> SimpleUploadedFile:
    data = BytesIO()
    image = Image.new("RGB", (800, 600), "white")
    image.getexif()[270] = "private metadata"
    image.save(data, format="JPEG", exif=image.getexif())
    return SimpleUploadedFile("cover.jpg", data.getvalue(), "image/jpeg")


class PublicationImageTests(TestCase):
    def test_guest_only_sees_images_while_their_note_is_published(self) -> None:
        note = Publication.objects.create(title="Склад", slug="warehouse", content="Текст")
        author = Client()
        author.force_login(User.objects.create_superuser("author", password=None))
        target = reverse("publication_media:upload", args=[note.pk])
        guest = Client()

        with TemporaryDirectory() as directory, self.settings(MEDIA_ROOT=Path(directory)):
            self.assertEqual(guest.post(target, {"image": image_upload()}).status_code, 302)
            invalid = SimpleUploadedFile("not-an-image.jpg", b"text", "image/jpeg")
            self.assertEqual(author.post(target, {"image": invalid}).status_code, 400)
            response = author.post(target, {"image": image_upload(), "cover": "1", "alt": "Полки"})
            self.assertEqual(response.status_code, 201)
            url = response.json()["url"]
            self.assertEqual(guest.get(url).status_code, 404)
            preview = author.get(url)
            self.assertEqual(preview.status_code, 200)
            preview.close()

            note.status = Publication.Status.PUBLISHED
            note.save()
            public = guest.get(url.replace("/large/", "/small/"))
            self.assertEqual(public.status_code, 200)
            self.assertEqual(public["Content-Type"], "image/webp")
            assert isinstance(public, FileResponse)
            with Image.open(BytesIO(b"".join(public.streaming_content))) as result:
                self.assertEqual(result.size, (480, 360))
                self.assertFalse(result.getexif())
            public.close()
            self.assertEqual(guest.get(url.replace("/large/", "/original/")).status_code, 404)

            inline = author.post(target, {"image": image_upload(), "alt": "График"})
            inline_url = inline.json()["url"]
            self.assertEqual(guest.get(inline_url).status_code, 404)
            note.content += f"\n\n![График]({inline_url})"
            note.save()
            embedded = guest.get(inline_url)
            self.assertEqual(embedded.status_code, 200)
            embedded.close()

            note.status = Publication.Status.DRAFT
            note.save()
            self.assertEqual(guest.get(url).status_code, 404)
