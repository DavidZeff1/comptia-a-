"""Render the study diagrams and embed their assets for offline use."""
import base64
from html import escape
import json
from pathlib import Path
import re


ASSETS = Path(__file__).resolve().parent / "assets" / "visuals"
DIAGRAMS = Path(__file__).resolve().parent / "src" / "visuals.json"
LAYOUTS = {"compare", "flow", "branch", "stack"}
OBJECTIVE = re.compile(r'(<section class="obj" id="([^"]+)">.*?<p class="goal">.*?</p>)', re.S)
VISUAL_MARKER = re.compile(r'<!--VISUAL:([a-z-]+)-->')
PHOTO_MARKER = re.compile(r'<!--PHOTOS:([a-z0-9,-]+)-->')
SPRITE_COLUMNS = 8


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def image_uri(path):
    content = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/webp;base64,{content}"


def photo_card(photo, key):
    credit = f'<a href="{escape(photo["source"])}">{escape(photo["author"])}</a>'
    license_name = escape(photo["license"])
    if photo["license_url"]:
        license_name = f'<a href="{escape(photo["license_url"])}">{license_name}</a>'
    return (
        '<figure class="study-photo">'
        f'<img width="{photo["width"]}" height="{photo["height"]}" '
        f'loading="lazy" decoding="async" alt="{escape(photo["alt"])}" data-study-photo="{escape(key)}">'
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


def add_visuals(template, lessons):
    diagrams = read_json(DIAGRAMS)
    photos = read_json(ASSETS / "photos.json")
    icons = read_json(ASSETS / "icons.json")
    columns = SPRITE_COLUMNS
    rows = (len(icons) + columns - 1) // columns
    positions = {
        icon: (index % columns * 100 / (columns - 1), index // columns * 100 / (rows - 1))
        for index, icon in enumerate(icons)
    }
    used = set()
    used_photos = set()

    def render_photos(keys):
        used_photos.update(keys)
        cards = "\n".join(photo_card(photos[key], key) for key in keys)
        return f'<div class="study-photos">\n{cards}\n</div>'

    def render(key):
        used.add(key)
        diagram = diagrams[key]
        markup = diagram_markup(diagram, positions)
        if keys := diagram.get("photos"):
            markup += "\n" + render_photos(keys)
        return markup

    lessons = OBJECTIVE.sub(lambda match: match[1] + "\n" + render(match[2]), lessons)
    lessons = PHOTO_MARKER.sub(lambda match: render_photos(match[1].split(",")), lessons)
    template = VISUAL_MARKER.sub(lambda match: render(match[1]), template)
    if unused := set(diagrams) - used:
        raise ValueError(f"Unused study visuals {', '.join(sorted(unused))}")
    sources = {
        key: image_uri(ASSETS / f"{key}.webp")
        for key in sorted(used_photos)
    }
    template = template.replace("/*STUDY_PHOTOS*/", json.dumps(sources))
    template = template.replace("/*VISUAL_ICONS*/", image_uri(ASSETS / "icons.webp"))
    license_text = (ASSETS / "LUCIDE-LICENSE.txt").read_text(encoding="utf-8")
    template = template.replace("<!--VISUAL_ICON_LICENSE-->", f"<!--\n{license_text}-->")
    return template, lessons
