from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse
from django.utils.html import escape

from publications.models import Publication


class MarkdownEditorTests(TestCase):
    def test_author_previews_the_same_safe_markdown_that_readers_see(self) -> None:
        editor = Client()
        editor.force_login(User.objects.create_superuser("editor"))
        source = (
            "## Сводка\n\n"
            "> Вывод\n\n"
            "- **Данные**\n"
            "- [Работы](/projects/)\n\n"
            "<script>throw 1</script>\n\n"
            "[Локальный файл](file:///Users/example/private.md)\n\n"
            "[Ссылка](javascript:alert%281%29)"
        )
        publication = Publication.objects.create(
            title="Отчёт",
            slug="report",
            description="Описание",
            content=source,
        )
        render = reverse("admin:publications_render_markdown")
        live = editor.post(render, {"content": source}).json()["html"]
        private_url = reverse(
            "admin:publications_publication_preview", args=[publication.pk]
        )
        change = reverse("admin:publications_publication_change", args=[publication.pk])
        self.assertContains(editor.get(change), render)
        self.assertContains(editor.get(private_url), live)
        self.assertEqual(self.client.post(render, {"content": source}).status_code, 302)

        updated = editor.post(
            change,
            {
                "title": "Отчёт",
                "slug": "report",
                "section": "note",
                "description": "Описание",
                "content": source,
                "status": "published",
                "cover_size": "auto",
            },
        )
        self.assertEqual(updated.status_code, 302)
        self.assertContains(editor.get(change), escape(source))
        public = self.client.get(publication.get_absolute_url())
        self.assertContains(public, live)
        self.assertIn('<h2 id="article-сводка">Сводка</h2>', live)
        self.assertIn("<blockquote>", live)
        self.assertIn("<strong>Данные</strong>", live)
        self.assertIn('href="/projects/"', live)
        self.assertNotIn("<script>", live)
        self.assertNotIn('href="file:', live)
        self.assertNotIn('href="javascript:', live)
