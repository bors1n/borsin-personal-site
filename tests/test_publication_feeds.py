from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from publications.models import Publication, Tag


class PublicationFeedTests(TestCase):
    def test_only_a_published_project_can_be_featured(self) -> None:
        editor = Client()
        editor.force_login(User.objects.create_superuser("author", password=None))
        add = reverse("admin:publications_publication_add")
        for section, status, message in (
            ("note", "published", "Закрепить можно только проект."),
            ("project", "draft", "Сначала опубликуйте проект."),
        ):
            response = editor.post(
                add,
                {
                    "title": "Избранное",
                    "slug": "featured",
                    "description": "Описание",
                    "content": "Текст",
                    "section": section,
                    "status": status,
                    "cover_size": "auto",
                    "is_featured": "on",
                },
            )
            self.assertContains(response, message)
            self.assertNotContains(self.client.get("/"), "featured-card")

    def test_home_places_one_featured_project_before_chronological_cards(self) -> None:
        note = self.create_publication("Заметка о складе", "warehouse")
        featured = self.create_publication(
            "Первый проект", "first", Publication.Section.PROJECT
        )
        new = self.create_publication("Новая заметка", "latest")
        self.create_publication("Секретный черновик", "draft", status=Publication.Status.DRAFT)

        admin = Client()
        admin.force_login(User.objects.create_superuser("author", password=None))
        target = reverse("admin:publications_publication_change", args=[featured.pk])
        payload = {
            "title": featured.title,
            "description": featured.description,
            "content": featured.content,
            "status": Publication.Status.PUBLISHED,
            "cover_size": "xl",
            "is_featured": "on",
        }
        self.assertEqual(admin.post(target, payload).status_code, 302)

        page = self.client.get("/")
        self.assertContains(page, featured.get_absolute_url(), count=1)
        self.assertNotContains(page, "Секретный черновик")
        html = page.content.decode()
        self.assertLess(html.index(featured.get_absolute_url()), html.index(new.get_absolute_url()))
        self.assertLess(html.index(new.get_absolute_url()), html.index(note.get_absolute_url()))

        replacement = self.create_publication(
            "Другой проект", "second", Publication.Section.PROJECT
        )
        target = reverse("admin:publications_publication_change", args=[replacement.pk])
        self.assertEqual(admin.post(target, {**payload, "title": replacement.title}).status_code, 302)
        page = self.client.get("/")
        self.assertContains(page, "featured-card", count=1)
        html = page.content.decode()
        self.assertLess(html.index(replacement.get_absolute_url()), html.index(new.get_absolute_url()))

        self.assertEqual(admin.post(target, {**payload, "status": Publication.Status.DRAFT}).status_code, 302)
        page = self.client.get("/")
        self.assertNotContains(page, "featured-card")
        self.assertNotContains(page, replacement.get_absolute_url())
        self.assertContains(page, featured.get_absolute_url())

    def test_sections_tags_and_casefolded_search_exclude_drafts(self) -> None:
        note = self.create_publication("Отчёт по складу", "report")
        project = self.create_publication("Модель", "model", Publication.Section.PROJECT)
        draft = self.create_publication("Черновик", "draft", status=Publication.Status.DRAFT)
        tag = Tag.objects.create(name="Логистика", slug="logistics")
        for publication in (note, project, draft):
            publication.tags.add(tag)

        self.assertContains(self.client.get("/notes/"), note.get_absolute_url())
        self.assertNotContains(self.client.get("/notes/"), project.get_absolute_url())
        self.assertContains(self.client.get("/projects/"), project.get_absolute_url())
        self.assertContains(self.client.get(note.get_absolute_url()), "/tags/logistics/")
        tags_response = self.client.get("/tags/logistics/")
        self.assertContains(tags_response, note.get_absolute_url())
        self.assertContains(tags_response, project.get_absolute_url())
        self.assertNotContains(tags_response, draft.get_absolute_url())

        search_response = self.client.get("/search/", {"q": "ЁЖ"})
        self.assertContains(search_response, note.get_absolute_url())
        self.assertContains(search_response, project.get_absolute_url())
        self.assertNotContains(search_response, draft.get_absolute_url())
        self.assertContains(self.client.get("/search/", {"q": "СКЛАДУ"}), note.get_absolute_url())
        self.assertContains(self.client.get("/search/", {"q": "zzzz"}), "ничего не найдено")

    def create_publication(
        self,
        title: str,
        slug: str,
        section: Publication.Section = Publication.Section.NOTE,
        status: Publication.Status = Publication.Status.PUBLISHED,
    ) -> Publication:
        return Publication.objects.create(
            title=title, slug=slug, section=section, status=status,
            description="Описание", content="В тексте есть ёж.",
        )
