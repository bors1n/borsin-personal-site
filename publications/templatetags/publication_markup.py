from django import template
from django.utils.safestring import SafeString, mark_safe

from publications.markup import ArticleMarkup, render_article, render_markdown

register = template.Library()


@register.filter
def markdown(source: str) -> SafeString:
    return mark_safe(render_markdown(source))


@register.filter
def article_markup(source: str) -> ArticleMarkup:
    article = render_article(source)
    return ArticleMarkup(mark_safe(article.html), article.toc, article.reading_minutes)
