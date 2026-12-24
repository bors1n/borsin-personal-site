from django.contrib import admin
from django.urls import include, path

from pages.seo import robots_txt, sitemap_xml

urlpatterns = [
    path("robots.txt", robots_txt, name="robots"),
    path("sitemap.xml", sitemap_xml, name="sitemap"),
    path("", include("pages.urls")),
    path("", include("pages.catalog_urls")),
    path("admin/", admin.site.urls),
    path("", include("publications.urls")),
    path("", include("publications.media_urls")),
    path("", include("site_stats.urls")),
]
