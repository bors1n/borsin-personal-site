from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from publications.models import Publication


class VideoPublicationTests(TestCase):
    def setUp(self) -> None:
        self.editor = User.objects.create_superuser("video-editor")
        self.admin_add_url = reverse("admin:publications_publication_add")

    def test_published_video_has_provider_player_and_original_link(self) -> None:
        examples = (
            (
                "https://www.youtube.com/watch?v=BVABCD12345",
                "https://www.youtube-nocookie.com/embed/BVABCD12345",
                "https://www.youtube.com/watch?v=BVABCD12345",
                False,
            ),
            (
                "https://www.youtube.com/shorts/BVABCD12345?si=example",
                "https://www.youtube-nocookie.com/embed/BVABCD12345",
                "https://www.youtube.com/shorts/BVABCD12345",
                True,
            ),
            (
                "https://www.instagram.com/reel/CodexExample/",
                "https://www.instagram.com/reel/CodexExample/embed/",
                "https://www.instagram.com/reel/CodexExample/",
                True,
            ),
            (
                "https://vkvideo.ru/video-123_456",
                "https://vkvideo.ru/video_ext.php?oid=-123&amp;id=456",
                "https://vkvideo.ru/video-123_456",
                False,
            ),
            (
                "https://rutube.ru/video/0123456789abcdef0123456789abcdef/",
                "https://rutube.ru/play/embed/0123456789abcdef0123456789abcdef/",
                "https://rutube.ru/video/0123456789abcdef0123456789abcdef/",
                False,
            ),
        )
        for index, (url, player, original, portrait) in enumerate(examples):
            with self.subTest(url=url):
                publication = Publication.objects.create(
                    title="Видеозаметка",
                    slug=f"video-{index}",
                    description="Описание ролика.",
                    content="Подробности к видео.",
                    video_url=url,
                    status=Publication.Status.PUBLISHED,
                )
                response = self.client.get(publication.get_absolute_url())
                self.assertContains(response, f'src="{player}"')
                self.assertContains(response, f'href="{original}"')
                self.assertContains(response, "Смотреть на")
                self.assertContains(response, "Подробности к видео.")
                if portrait:
                    self.assertContains(response, "video-player--portrait")
                else:
                    self.assertNotContains(response, "video-player--portrait")

    def test_editor_sees_helpful_validation_error_for_invalid_source(self) -> None:
        self.client.force_login(self.editor)
        response = self.client.post(
            self.admin_add_url,
            {
                "title": "Видеозаметка",
                "section": "note",
                "slug": "bad-video",
                "description": "Описание ролика.",
                "content": "Подробности.",
                "cover_size": "auto",
                "status": "draft",
                "video_url": "https://youtube.com.example.org/watch?v=BVABCD12345",
            },
        )
        self.assertContains(response, "Вставьте прямую ссылку на видео")
        self.assertFalse(Publication.objects.filter(slug="bad-video").exists())
