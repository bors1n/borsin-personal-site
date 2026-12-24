from django.test import TestCase

from publications.models import Publication


class AboutPageTests(TestCase):
    def test_both_home_links_open_the_profile(self) -> None:
        home = self.client.get("/")
        self.assertContains(home, 'class="mast" href="/about/"')
        self.assertContains(home, 'class="more" href="/about/"')

        profile = self.client.get("/about/")
        self.assertContains(profile, "<h1>Обо мне</h1>")
        self.assertContains(profile, "Профессиональный путь")
        self.assertContains(profile, 'href="https://github.com/bors1n"')
        self.assertNotContains(profile, 'href=""')

    def test_profile_only_links_to_published_work(self) -> None:
        history = Publication.objects.create(
            title="История смены профессии",
            slug="career-change",
            description="История.",
            content="Мой путь.",
        )
        self.assertNotContains(self.client.get("/about/"), history.get_absolute_url())
        history.status = Publication.Status.PUBLISHED
        history.save()
        self.assertContains(self.client.get("/about/"), history.get_absolute_url())
