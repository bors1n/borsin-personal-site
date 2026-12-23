from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse


class HomePageTests(SimpleTestCase):
    def test_guest_can_open_russian_home_page(self) -> None:
        response = self.client.get("/")

        self.assertContains(response, '<html lang="ru">')
        self.assertContains(response, "Александр Борсин")


class AdminAccessTests(TestCase):
    def test_guest_is_sent_to_the_admin_login_form(self) -> None:
        admin_url = reverse("admin:index")
        login_url = reverse("admin:login")
        response = self.client.get(admin_url, follow=True)

        self.assertRedirects(response, f"{login_url}?next={admin_url}")
        self.assertContains(response, 'name="password"')

    def test_administrator_can_sign_in_and_sign_out(self) -> None:
        password = "test-only-staff-password"
        User.objects.create_superuser("editor", password=password)
        admin_url = reverse("admin:index")
        login_url = reverse("admin:login")

        response = self.client.post(
            login_url,
            {"username": "editor", "password": password, "next": admin_url},
            follow=True,
        )
        self.assertRedirects(response, admin_url)
        self.assertContains(response, reverse("admin:auth_user_changelist"))

        self.client.post(reverse("admin:logout"))
        self.assertRedirects(
            self.client.get(admin_url), f"{login_url}?next={admin_url}"
        )

    def test_public_account_cannot_open_admin(self) -> None:
        visitor = User.objects.create_user("visitor")
        self.client.force_login(visitor)
        admin_url = reverse("admin:index")

        self.assertRedirects(
            self.client.get(admin_url), f"{reverse('admin:login')}?next={admin_url}"
        )
