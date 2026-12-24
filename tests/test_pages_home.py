from django.test import TestCase


class HomeLayoutTests(TestCase):
    def test_home_shows_the_public_navigation_and_mobile_menu_control(self) -> None:
        response = self.client.get("/")

        self.assertContains(response, 'aria-current="page">Все</a>')
        self.assertContains(response, 'href="/notes/">Заметки</a>')
        self.assertContains(response, 'href="/projects/">Проекты</a>')
        self.assertContains(response, 'aria-controls="site-nav"')
        self.assertContains(response, 'aria-expanded="false"')
        self.assertContains(response, "аналитик данных")
