from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlencode, urlsplit

from django.core.exceptions import ValidationError


@dataclass(frozen=True)
class VideoEmbed:
    provider: str
    player_url: str
    original_url: str
    portrait: bool = False


_YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com"}
_INSTAGRAM_HOSTS = {"instagram.com", "www.instagram.com"}
_VK_HOSTS = {"vk.com", "www.vk.com", "m.vk.com", "vkvideo.ru", "www.vkvideo.ru", "m.vkvideo.ru"}
_RUTUBE_HOSTS = {"rutube.ru", "www.rutube.ru"}


def parse_video_url(value: str) -> VideoEmbed | None:
    if not value or any(char.isspace() or char == "\\" for char in value):
        return None

    try:
        url = urlsplit(value)
        if (
            url.scheme not in {"http", "https"}
            or url.username is not None
            or url.password is not None
            or url.port is not None
        ):
            return None
        host = url.hostname
    except ValueError:
        return None

    path = url.path.removesuffix("/")
    if host in _YOUTUBE_HOSTS or host == "youtu.be":
        return _youtube(host, path, url.query)
    if host in _INSTAGRAM_HOSTS:
        return _instagram(path)
    if host in _VK_HOSTS:
        return _vk(path, url.query)
    if host in _RUTUBE_HOSTS:
        return _rutube(path)
    return None


def _youtube(host: str | None, path: str, query: str) -> VideoEmbed | None:
    portrait = False
    if host == "youtu.be":
        video_id = path.removeprefix("/")
    elif path == "/watch":
        video_id = parse_qs(query).get("v", [""])[0]
    elif path.startswith("/shorts/"):
        portrait = True
        video_id = path.removeprefix("/shorts/")
    else:
        return None

    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        return None
    original_path = f"shorts/{video_id}" if portrait else f"watch?v={video_id}"
    return VideoEmbed(
        "YouTube",
        f"https://www.youtube-nocookie.com/embed/{video_id}",
        f"https://www.youtube.com/{original_path}",
        portrait=portrait,
    )


def _instagram(path: str) -> VideoEmbed | None:
    match = re.fullmatch(r"/reels?/([A-Za-z0-9_-]{1,32})", path)
    if match is None:
        return None
    original = f"https://www.instagram.com/reel/{match[1]}/"
    return VideoEmbed("Instagram", f"{original}embed/", original, portrait=True)


def _vk(path: str, query: str) -> VideoEmbed | None:
    params = parse_qs(query)
    if path == "/video_ext.php":
        owner = params.get("oid", [""])[0]
        video_id = params.get("id", [""])[0]
        candidate = f"video{owner}_{video_id}"
    else:
        candidate = params.get("z", [path.removeprefix("/")])[0].split("/", 1)[0]

    match = re.fullmatch(r"video(-?[0-9]{1,20})_([0-9]{1,20})", candidate)
    if match is None:
        return None
    owner, video_id = match.groups()
    embed_query = urlencode({"oid": owner, "id": video_id})
    return VideoEmbed(
        "VK Видео",
        f"https://vkvideo.ru/video_ext.php?{embed_query}",
        f"https://vkvideo.ru/video{owner}_{video_id}",
    )


def _rutube(path: str) -> VideoEmbed | None:
    match = re.fullmatch(r"/(video|shorts|play/embed)/([a-fA-F0-9]{32})", path)
    if match is None:
        return None
    section, video_id = match.groups()
    original_section = "shorts" if section == "shorts" else "video"
    return VideoEmbed(
        "Rutube",
        f"https://rutube.ru/play/embed/{video_id}/",
        f"https://rutube.ru/{original_section}/{video_id}/",
    )


def validate_video_url(value: str) -> None:
    if parse_video_url(value) is None:
        raise ValidationError(
            "Вставьте прямую ссылку на видео с YouTube, Instagram Reels, VK Видео или Rutube.",
            code="unsupported_video_url",
        )
