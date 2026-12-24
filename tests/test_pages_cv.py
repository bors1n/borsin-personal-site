from contextlib import closing

from django.http import StreamingHttpResponse
from django.test import TestCase


class CVPageTests(TestCase):
    def test_cv_opens_from_direct_url_and_header(self) -> None:
        self.assertContains(self.client.get("/"), 'href="/cv/" aria-label="Резюме"')

        cv = self.client.get("/cv/")
        self.assertContains(cv, "<h1>Резюме</h1>")
        self.assertContains(cv, "Демонстрационное резюме")
        self.assertContains(cv, 'href="/cv/download/"')

    def test_resume_download_is_a_pdf_attachment(self) -> None:
        with closing(self.client.get("/cv/download/")) as response:
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers["Content-Type"], "application/pdf")
            self.assertIn("attachment", response.headers["Content-Disposition"])
            assert isinstance(response, StreamingHttpResponse)
            self.assertTrue(b"".join(response.streaming_content).startswith(b"%PDF-"))
