from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from publications.models import Publication
from tests.test_publication_images import image_upload


class PublicationGalleryTests(TestCase):
    def test_gallery_keeps_order_and_captions_on_publication(self) -> None:
        note = Publication.objects.create(
            title="Проверка полок", slug="shelves", description="Исследование", content="Текст"
        )
        editor = Client()
        editor.force_login(User.objects.create_superuser("editor"))
        upload = reverse("publication_media:upload", args=[note.pk])
        change = reverse("admin:publications_publication_change", args=[note.pk])
        preview = reverse("admin:publications_publication_preview", args=[note.pk])
        with TemporaryDirectory() as directory, self.settings(MEDIA_ROOT=Path(directory)):
            before = editor.post(upload, {"image": image_upload(), "alt": "До изменений"})
            after = editor.post(upload, {"image": image_upload(), "alt": "После изменений"})
            self.assertEqual(before.status_code, 201)
            self.assertEqual(after.status_code, 201)
            before_url, after_url = before.json()["url"], after.json()["url"]

            form = {
                "title": note.title, "slug": note.slug, "section": "note",
                "description": note.description, "cover_size": "auto",
                "content": (
                    "::: gallery\n"
                    f'![После изменений]({after_url} "Фото после")  \n'
                    f'![До изменений]({before_url} "Фото до")\n'
                    ":::\n"
                ),
                "status": "draft",
            }
            self.assertEqual(editor.post(change, form).status_code, 302)
            draft = editor.get(preview)
            self.assertContains(draft, 'class="gallery"')
            self.assertContains(draft, "<figcaption>Фото после</figcaption>")
            self.assertContains(draft, 'alt="До изменений"')
            self.assertEqual(self.client.get(before_url).status_code, 404)

            self.assertEqual(
                editor.post(change, {**form, "status": "published"}).status_code, 302
            )
            response = self.client.get(note.get_absolute_url())
            self.assertContains(response, "<figure>", count=2)
            self.assertNotContains(response, "<br")
            self.assertContains(response, "<figcaption>Фото до</figcaption>")
            self.assertContains(response, 'alt="После изменений"')
            visible = response.content.decode()
            self.assertLess(visible.index(after_url), visible.index(before_url))
            self.assertContains(editor.get(change), "Фото после")

            self.assertEqual(editor.post(change, form).status_code, 302)
            self.assertEqual(self.client.get(before_url).status_code, 404)
            self.assertEqual(self.client.get(after_url).status_code, 404)
