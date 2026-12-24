from django import template

from ..video import parse_video_url

register = template.Library()
register.filter("video_embed", parse_video_url)
