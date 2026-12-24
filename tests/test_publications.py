from datetime import datetime, timezone
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse


class PublicationLifecycleTests(TestCase):
    def test_editor_publishes_a_note_after_private_preview(self) -> None:
        editor = Client()
        editor.force_login(User.objects.create_superuser("editor"))
        add = reverse("admin:publications_publication_add")
        form = {
            "title": "Первая заметка",
            "section": "note",
            "slug": "first-note",
            "description": "Краткое описание заметки",
            "content": "Текст заметки",
            "status": "draft",
            "cover_size": "auto",
            "_continue": "1",
        }

        created = editor.post(add, form)
        self.assertEqual(created.status_code, 302)
        change = created.headers["Location"]
        preview = change.removesuffix("change/") + "preview/"
        public = "/notes/first-note/"
        self.assertContains(editor.get(change), preview)
        self.assertContains(editor.get(preview), "Текст заметки")
        self.assertEqual(self.client.get(preview).status_code, 302)
        self.assertEqual(self.client.get(public).status_code, 404)

        duplicate = editor.post(add, form)
        self.assertEqual(duplicate.status_code, 200)
        self.assertTrue(duplicate.context["adminform"].form.non_field_errors())

        first_publication = datetime(2026, 1, 2, 0, tzinfo=timezone.utc)
        with patch("django.utils.timezone.now", return_value=first_publication):
            published = editor.post(change, {**form, "status": "published"})
        self.assertEqual(published.status_code, 302)
        self.assertContains(self.client.get(public), "Текст заметки")
        self.assertContains(self.client.get(public), "Краткое описание заметки")
        self.assertContains(self.client.get(public), "2026-01-02T10:00:00+10:00")

        correction = datetime(2026, 1, 3, 0, tzinfo=timezone.utc)
        with patch("django.utils.timezone.now", return_value=correction):
            corrected = editor.post(
                change,
                {**form, "status": "published", "slug": "moved", "content": "Правка"},
            )
        self.assertEqual(corrected.status_code, 302)
        self.assertContains(self.client.get(public), "Правка")
        self.assertContains(self.client.get(public), "2026-01-02T10:00:00+10:00")
        self.assertContains(editor.get(change), "3 января 2026 г.")
        self.assertEqual(self.client.get("/notes/moved/").status_code, 404)

        withdrawn = editor.post(change, form)
        self.assertEqual(withdrawn.status_code, 302)
        self.assertEqual(self.client.get(public).status_code, 404)
        self.assertContains(editor.get(preview), "Текст заметки")
