import csv
import io

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from publications.models import Publication


class StatisticsTests(TestCase):
    def test_staff_report_counts_views_and_project_links_without_previews(self) -> None:
        project = Publication.objects.create(
            title="Инструмент для исследования",
            slug="research-tool",
            description="Проект для анализа",
            content="Описание проекта",
            section=Publication.Section.PROJECT,
            status=Publication.Status.PUBLISHED,
            project_url="https://example.com/product",
            github_url="https://github.com/example/research-tool",
        )
        Publication.objects.create(
            title="Закрытая заметка",
            slug="draft",
            content="Ещё редактируется",
            section=Publication.Section.NOTE,
        )

        report_url = reverse("admin:site_stats_publicationstatistics_changelist")
        export_url = reverse("admin:site_stats_publicationstatistics_export")
        self.assertEqual(self.client.get(report_url).status_code, 302)
        self.assertEqual(self.client.get(export_url).status_code, 302)

        public_url = project.get_absolute_url()
        product = reverse("site_stats:project_exit", args=[project.slug, "product"])
        source = reverse("site_stats:project_exit", args=[project.slug, "github"])
        self.assertContains(self.client.get(public_url), product)
        self.assertEqual(self.client.head(public_url).status_code, 200)
        self.assertRedirects(
            self.client.get(product), "https://example.com/product", fetch_redirect_response=False
        )
        self.assertRedirects(
            self.client.get(source),
            "https://github.com/example/research-tool",
            fetch_redirect_response=False,
        )

        staff = User.objects.create_user("staff", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(export_url).status_code, 403)

        editor = User.objects.create_superuser("editor")
        self.client.force_login(editor)
        preview = reverse("admin:publications_publication_preview", args=[project.pk])
        self.assertContains(self.client.get(preview), project.project_url)
        report = self.client.get(report_url)
        self.assertContains(report, "Опубликовано материалов")
        self.assertContains(report, project.title)
        self.assertNotContains(report, "Закрытая заметка")

        export = self.client.get(export_url)
        self.assertEqual(export.status_code, 200)
        self.assertEqual(export["Content-Type"], "text/csv; charset=utf-8")
        rows = list(csv.DictReader(io.StringIO(export.content.decode("utf-8-sig"))))
        self.assertEqual(
            rows,
            [{
                "Публикация": project.title,
                "Раздел": "Проект",
                "Адрес": public_url,
                "Просмотры": "1",
                "Переходы к продукту": "1",
                "Переходы к репозиторию": "1",
            }],
        )

    def test_project_redirect_closes_when_publication_returns_to_draft(self) -> None:
        project = Publication.objects.create(
            title="Скрытый проект",
            slug="hidden-project",
            section=Publication.Section.PROJECT,
            status=Publication.Status.DRAFT,
            project_url="https://example.com/product",
        )
        product_url = reverse("site_stats:project_exit", args=[project.slug, "product"])
        self.assertEqual(self.client.get(product_url).status_code, 404)
