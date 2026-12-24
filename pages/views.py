import os
from pathlib import Path

from django.http import FileResponse, HttpRequest, HttpResponse
from django.shortcuts import render

from pages.feeds import home_feed
from publications.models import Publication


def home(request: HttpRequest) -> HttpResponse:
    return render(
        request,
        "home.html",
        {**home_feed(), "demo_content": os.environ.get("DJANGO_DEMO_CONTENT") == "1"},
    )


def about(request: HttpRequest) -> HttpResponse:
    published = Publication.objects.published()
    return render(
        request,
        "about.html",
        {
            "history": published.filter(
                section=Publication.Section.NOTE, slug="career-change"
            ).first(),
            "projects": published.filter(section=Publication.Section.PROJECT)[:2],
        },
    )


def cv(request: HttpRequest) -> HttpResponse:
    return render(request, "cv.html")


def cv_download(request: HttpRequest) -> FileResponse:
    pdf = Path(__file__).with_name("assets") / "borsin-cv-sample.pdf"
    return FileResponse(
        pdf.open("rb"),
        as_attachment=True,
        filename=pdf.name,
        content_type="application/pdf",
    )
