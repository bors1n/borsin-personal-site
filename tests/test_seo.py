import xml.etree.ElementTree as ET

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from publication_media.models import PublicationImage
from publications.models import Publication, Tag


class PublicMetadataTests(TestCase):
    def test_preview_environment_has_noindex_and_no_sitemap(self) -> None:
        page = self.client.get("/")
        self.assertContains(page, 'name="robots" content="noindex"')
        self.assertEqual(page.headers["X-Robots-Tag"], "noindex")
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /")
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 404)

    @override_settings(SITE_INDEXABLE=True, SITE_URL="https://borsin.example")
    def test_publication_metadata_and_sitemap_follow_public_status(self) -> None:
        note = Publication.objects.create(
            title="О чём говорят данные",
            slug="data",
            description="Проверяю вывод по исходной выборке.",
            content="Описание метода.",
        )
        note.tags.add(Tag.objects.create(name="Аналитика", slug="analytics"))
        cover = PublicationImage.objects.create(
            publication=note, is_cover=True, small_width=480, large_width=1280
        )
        path = note.get_absolute_url()
        address = f"https://borsin.example{path}"
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertNotContains(self.client.get("/sitemap.xml"), address)

        note.status = Publication.Status.PUBLISHED
        note.save(update_fields=["status"])
        public = self.client.get(f"{path}?utm_source=test")
        self.assertContains(public, f'<link rel="canonical" href="{address}">')
        self.assertContains(public, 'property="og:title" content="О чём говорят данные')
        self.assertContains(public, 'name="description" content="Проверяю вывод по исходной выборке."')
        self.assertContains(public, f'property="og:image" content="https://borsin.example{cover.get_absolute_url()}"')
        self.assertNotContains(public, 'name="robots" content="noindex"')

        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        locations = {
            entry.text
            for entry in ET.fromstring(sitemap.content).iter(
                "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
            )
        }
        self.assertIn(address, locations)
        self.assertIn("https://borsin.example/tags/analytics/", locations)
        self.assertNotIn("https://borsin.example/search/", locations)
        self.assertContains(self.client.get("/robots.txt"), "Sitemap: https://borsin.example/sitemap.xml")
        self.assertContains(self.client.get("/search/?q=данные"), 'name="robots" content="noindex"')

        self.client.force_login(User.objects.create_superuser("editor"))
        preview = self.client.get(reverse("admin:publications_publication_preview", args=[note.pk]))
        self.assertContains(preview, 'name="robots" content="noindex"')
        self.assertNotContains(preview, 'property="og:title"')
        self.assertNotContains(preview, 'rel="canonical"')
        self.client.logout()

        note.status = Publication.Status.DRAFT
        note.save(update_fields=["status"])
        self.assertEqual(self.client.get(path).status_code, 404)
        sitemap = self.client.get("/sitemap.xml")
        self.assertNotContains(sitemap, address)
        self.assertNotContains(sitemap, "/tags/analytics/")
