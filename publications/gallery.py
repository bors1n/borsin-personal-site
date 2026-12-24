from collections.abc import Sequence

from markdown_it.common.utils import escapeHtml
from markdown_it.renderer import RendererHTML
from markdown_it.token import Token
from markdown_it.utils import EnvType, OptionsDict


class PublicationRenderer(RendererHTML):
    def gallery_image(
        self, tokens: Sequence[Token], index: int, options: OptionsDict, env: EnvType
    ) -> str:
        image = tokens[index]
        caption = image.attrGet("title")
        image.attrSet("loading", "lazy")
        image.attrSet("decoding", "async")
        rendered = self.image(tokens, index, options, env)
        if caption:
            rendered += f"<figcaption>{escapeHtml(str(caption))}</figcaption>"
        return f"<figure>{rendered}</figure>"


def prepare_gallery_images(tokens: list[Token]) -> None:
    depth = 0
    for index, token in enumerate(tokens):
        if token.type == "container_gallery_open":
            depth += 1
        elif token.type == "container_gallery_close":
            depth -= 1
        elif depth and token.type == "inline" and token.children and 0 < index < len(tokens) - 1:
            before, after = tokens[index - 1], tokens[index + 1]
            if before.type != "paragraph_open" or after.type != "paragraph_close":
                continue
            images = [child for child in token.children if child.type == "image"]
            if images and all(
                child.type in {"image", "softbreak", "hardbreak"}
                or (child.type == "text" and not child.content.strip())
                for child in token.children
            ):
                before.hidden = after.hidden = True
                token.children = images
                for image in images:
                    image.type = "gallery_image"
