from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse


class ProjectPublicationTests(TestCase):
    def test_project_appears_in_portfolio_when_published(self) -> None:
        editor = Client()
        editor.force_login(User.objects.create_superuser("editor"))
        form = {
            "title": "Дневник тренировок",
            "section": "project",
            "slug": "training-log",
            "description": "Собственный проект",
            "content": "Описание проекта",
            "contribution": "Спроектировал дневник",
            "technologies": "Django, SQLite",
            "project_url": "https://product.example.test/app",
            "github_url": "https://github.com/example/training-log",
            "project_status": "in_progress",
            "status": "draft",
            "cover_size": "auto",
            "_continue": "1",
        }
        created = editor.post(reverse("admin:publications_publication_add"), form)
        self.assertEqual(created.status_code, 302)
        change = created.headers["Location"]
        public = "/projects/training-log/"
        listing = "/projects/"

        self.assertEqual(self.client.get(public).status_code, 404)
        self.assertNotContains(self.client.get(listing), form["title"])
        self.assertEqual(
            editor.post(change, {**form, "status": "published"}).status_code, 302
        )
        response = self.client.get(public)
        self.assertContains(response, "В разработке")
        self.assertContains(response, "Спроектировал дневник")
        self.assertContains(response, "Django, SQLite")
        product_link = reverse("site_stats:project_exit", args=[form["slug"], "product"])
        github_link = reverse("site_stats:project_exit", args=[form["slug"], "github"])
        self.assertContains(response, f'href="{product_link}"')
        self.assertContains(response, f'href="{github_link}"')
        self.assertRedirects(
            self.client.get(product_link), form["project_url"], fetch_redirect_response=False
        )
        self.assertRedirects(
            self.client.get(github_link), form["github_url"], fetch_redirect_response=False
        )
        self.assertContains(self.client.get(listing), f'href="{public}"', count=1)
        self.assertEqual(self.client.get("/notes/training-log/").status_code, 404)

        self.assertEqual(
            editor.post(
                change,
                {**form, "status": "published", "project_status": "archived", "project_url": ""},
            ).status_code,
            302,
        )
        response = self.client.get(public)
        self.assertContains(response, "Архив")
        self.assertNotContains(response, product_link)
        self.assertEqual(self.client.get(product_link).status_code, 404)
