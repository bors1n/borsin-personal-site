from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from publications.models import Publication


class TechnicalArticleTests(TestCase):
    def test_article_has_technical_markup_and_unique_heading_links(self) -> None:
        note = Publication.objects.create(
            title="Оценка среднего",
            slug="averages",
            description="Таблица и формулы",
            status=Publication.Status.PUBLISHED,
            content=(
                "## Выборка\n\n"
                "Точность зависит от $n$ наблюдений.\n\n"
                "| Группа | Число |\n| --- | --- |\n| A | 15 |\n\n"
                "## Выборка\n\n"
                "```python\nreturn 42\n```\n\n"
                "$$\n\\frac{1}{n}\n$$\n\n"
                "```mermaid\nflowchart LR\nA-->B\n```\n\n"
                "## Итог\n\n" + "Выводы по расчёту. " * 120
            ),
        )
        response = self.client.get(note.get_absolute_url())
        self.assertContains(response, "<table>")
        self.assertContains(response, '<span class="k">return</span>')
        self.assertContains(response, '<span class="math inline">n</span>')
        self.assertContains(response, '<div class="math block">')
        self.assertContains(response, 'class="language-mermaid"')
        self.assertContains(response, 'aria-label="Оглавление"')
        self.assertContains(response, 'href="#article-выборка"')
        self.assertContains(response, 'id="article-выборка-2"')
        self.assertContains(response, 'href="#article-выборка-2"')
        self.assertContains(response, "мин чтения")

        editor = Client()
        editor.force_login(User.objects.create_superuser("editor"))
        preview = editor.get(
            reverse("admin:publications_publication_preview", args=[note.pk])
        )
        self.assertContains(preview, '<span class="math inline">n</span>')
        self.assertContains(preview, 'href="#article-выборка-2"')
