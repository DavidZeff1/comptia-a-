"""Render the study diagrams and reference photos."""
from html import escape
import json
from pathlib import Path
import re


ASSETS = Path(__file__).resolve().parent / "assets" / "visuals"
DIAGRAMS = Path(__file__).resolve().parent / "src" / "visuals.json"
LAYOUTS = {"compare", "flow", "branch", "stack"}
VISUAL_MARKER = re.compile(r'<!--VISUAL:([a-z-]+)-->')
PHOTO_MARKER = re.compile(r'<!--PHOTOS:([a-z0-9,-]+)-->')
SPRITE_COLUMNS = 8


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def photo_card(photo, key, root):
    credit = f'<a href="{escape(photo["source"])}">{escape(photo["author"])}</a>'
    license_name = escape(photo["license"])
    if photo["license_url"]:
        license_name = f'<a href="{escape(photo["license_url"])}">{license_name}</a>'
    source = f"{root}assets/visuals/{key}.webp"
    alt = escape(photo["alt"])
    image = (
        f'<img width="{photo["width"]}" height="{photo["height"]}" '
        f'loading="lazy" decoding="async" alt="{alt}" src="{source}">'
    )
    classes = "study-photo"
    if photo.get("kind") == "screenshot":
        classes += " study-screenshot"
        image = (
            f'<a class="study-image-zoom" href="{source}" '
            f'aria-label="Open full-size screenshot. {alt}" title="Open full-size screenshot">'
            f'{image}</a>'
        )
    return (
        f'<figure class="{classes}">{image}'
        f'<figcaption>{escape(photo["caption"])}'
        f'<small>{credit} · {license_name}</small></figcaption></figure>'
    )


def diagram_markup(diagram, icon_positions):
    layout = diagram["layout"]
    if layout not in LAYOUTS:
        raise ValueError(f"Unknown diagram layout {layout}")
    is_ordered = layout in {"flow", "stack"}
    tag = "ol" if is_ordered else "ul"
    items = []
    for icon, label, note in diagram["items"]:
        x, y = icon_positions[icon]
        items.append(
            '<li class="study-node">'
            '<span class="study-icon" aria-hidden="true" '
            f'style="--icon-x:{x:.4f}%;--icon-y:{y:.4f}%"></span>'
            f'<span class="study-node-text"><b>{escape(label)}</b>'
            f'<span>{escape(note)}</span></span></li>'
        )
    if layout == "branch":
        root, *branches = items
        nodes = (
            f'<ul class="study-origin" role="list">{root}</ul>'
            f'<ul class="study-nodes" role="list">{"".join(branches)}</ul>'
        )
    else:
        nodes = f'<{tag} class="study-nodes" role="list">{"".join(items)}</{tag}>'
    return (
        f'<figure class="study-visual study-{layout}">'
        f'<figcaption>{escape(diagram["title"])}</figcaption>'
        f'{nodes}</figure>'
    )


class Visuals:
    def __init__(self):
        self.diagrams = read_json(DIAGRAMS)
        self.photos = read_json(ASSETS / "photos.json")
        icons = read_json(ASSETS / "icons.json")
        columns = SPRITE_COLUMNS
        rows = (len(icons) + columns - 1) // columns
        self.positions = {
            icon: (index % columns * 100 / (columns - 1), index // columns * 100 / (rows - 1))
            for index, icon in enumerate(icons)
        }

    def render_photos(self, keys, root):
        cards = "\n".join(photo_card(self.photos[key], key, root) for key in keys)
        return f'<div class="study-photos">\n{cards}\n</div>'

    def render_diagram(self, key, root):
        diagram = self.diagrams[key]
        markup = diagram_markup(diagram, self.positions)
        if keys := diagram.get("photos"):
            markup += "\n" + self.render_photos(keys, root)
        return markup

    def render_markers(self, html, root):
        html = VISUAL_MARKER.sub(lambda match: self.render_diagram(match[1], root), html)
        return PHOTO_MARKER.sub(lambda match: self.render_photos(match[1].split(","), root), html)
