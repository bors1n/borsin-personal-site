from dataclasses import dataclass
from math import ceil
import re
from urllib.parse import urlsplit

from django.utils.text import slugify
from markdown_it import MarkdownIt
from markdown_it.token import Token
from mdit_py_plugins.container import container_plugin
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

from .gallery import PublicationRenderer, prepare_gallery_images


class PublicationMarkdown(MarkdownIt):
    def validateLink(self, url: str) -> bool:
        try:
            return (
                super().validateLink(url)
                and urlsplit(url).scheme.lower() in {"", "http", "https", "mailto"}
            )
        except ValueError:
            return False


def highlight_code(source: str, language: str, _attributes: str) -> str:
    if not language or language == "mermaid":
        return ""
    try:
        lexer = get_lexer_by_name(language)
    except ClassNotFound:
        return ""
    return str(highlight(source, lexer, HtmlFormatter(nowrap=True)))


markdown = (
    PublicationMarkdown(
        "commonmark",
        {"html": False, "highlight": highlight_code},
        renderer_cls=PublicationRenderer,
    )
    .enable("table")
    .use(container_plugin, "gallery")
    .use(dollarmath_plugin, allow_labels=False, allow_space=False, allow_digits=False)
)


@dataclass(frozen=True)
class Heading:
    anchor: str
    title: str


@dataclass(frozen=True)
class ArticleMarkup:
    html: str
    toc: tuple[Heading, ...]
    reading_minutes: int


def heading_links(tokens: list[Token]) -> tuple[Heading, ...]:
    headings: list[Heading] = []
    anchors: set[str] = set()
    for index, token in enumerate(tokens[:-1]):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1]
        title = "".join(
            item.content or (" " if item.type.endswith("break") else "")
            for item in inline.children or ()
        ).strip()
        if not title:
            continue
        stem = f"article-{slugify(title, allow_unicode=True) or 'section'}"
        anchor = stem
        suffix = 2
        while anchor in anchors:
            anchor = f"{stem}-{suffix}"
            suffix += 1
        anchors.add(anchor)
        token.attrSet("id", anchor)
        headings.append(Heading(anchor, title))
    return tuple(headings)


def render_article(source: str) -> ArticleMarkup:
    env: dict[str, object] = {}
    tokens = markdown.parse(source, env)
    headings = heading_links(tokens)
    prepare_gallery_images(tokens)
    words = sum(len(re.findall(r"\b\w+\b", token.content)) for token in tokens if token.type == "inline")
    html = str(markdown.renderer.render(tokens, markdown.options, env))
    return ArticleMarkup(
        html=html,
        toc=headings if words >= 200 and len(headings) >= 2 else (),
        reading_minutes=ceil(words / 200),
    )


def render_markdown(source: str) -> str:
    return render_article(source).html
