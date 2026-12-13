"""Build the static CompTIA A+ site from lessons and topic-tagged question banks."""
from dataclasses import dataclass
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

from visuals import Visuals


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src"
ORDER = ("c1d1", "c1d2", "c1d3", "c1d4", "c1d5", "c2d1", "c2d2", "c2d3", "c2d4")
UTILITIES = {"home": ("Start here", "index.html"), "exam": ("Practice sets", "practice.html"),
             "ports": ("Ports drill", "ports.html"), "acronyms": ("Acronyms", "acronyms.html")}
ARTICLE = re.compile(
    r'<article class="domain view" id="([^"]+)" data-core="(\d+)" data-num="([^"]+)" '
    r'data-title="([^"]+)" data-w="(\d+)" hidden>'
)
OBJECTIVE = re.compile(
    r'<section class="obj" id="([^"]+)">\s*<h2><span class="n">([^<]+)</span>([^<]+)</h2>'
    r'(.*?)</section>', re.S
)
GOAL = re.compile(r'\s*(<p class="goal">.*?</p>)\s*(<p class="overview">.*?</p>)', re.S)
FRAGMENT = re.compile(r'href="#([a-z0-9-]+)"')


@dataclass
class Lesson:
    id: str
    number: str
    title: str
    content: str


@dataclass
class Domain:
    id: str
    core: int
    number: str
    title: str
    weight: int
    lessons: list[Lesson]
    questions: list[dict]


class TextContent(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    @classmethod
    def extract(cls, markup):
        parser = cls()
        parser.feed(markup)
        return " ".join(" ".join(parser.parts).split())


def read_domain(domain_id):
    html = (SOURCE / f"{domain_id}.html").read_text(encoding="utf-8").strip()
    header = ARTICLE.match(html)
    if not header or header[1] != domain_id:
        raise ValueError(f"Invalid domain source {domain_id}")
    body = html[header.end():]
    lessons = [
        Lesson(lesson_id, unescape(number), unescape(title), content)
        for lesson_id, number, title, content in OBJECTIVE.findall(body)
    ]
    if not lessons or OBJECTIVE.sub("", body).strip() != "</article>":
        raise ValueError(f"Unread lesson content in {domain_id}")
    questions = json.loads((ROOT / "quiz" / f"{domain_id}.json").read_text(encoding="utf-8"))
    counts = {lesson.id: 0 for lesson in lessons}
    for question in questions:
        if (
            set(question) != {"q", "o", "a", "e", "topic"}
            or question["topic"] not in counts
            or not 0 <= question["a"] < len(question["o"])
        ):
            raise ValueError(f"Invalid question in {domain_id}: {question}")
        counts[question["topic"]] += 1
    if not all(counts.values()):
        raise ValueError(f"Every lesson needs quiz questions: {counts}")
    return Domain(domain_id, int(header[2]), header[3], unescape(header[4]), int(header[5]),
                  lessons, questions)


def link_to(root, page):
    if page in UTILITIES:
        return root + UTILITIES[page][1]
    return f"{root}learn/{page}.html"


def nav_link(root, route, label, page, lesson=False):
    current = ' aria-current="page"' if page == route else ""
    objective = f' data-objective="{route}"' if lesson else ""
    return (
        f'<a href="{link_to(root, route)}" data-route="{route}"{objective}{current}>'
        f'{escape(label)}</a>'
    )


def navigation(domains, root, page, active_domain):
    items = [f"<li>{nav_link(root, route, label, page)}</li>"
             for route, (label, _) in UTILITIES.items()]
    for core in (1, 2):
        items.append(f'<li class="grp">Core {core} (220-120{core})</li>')
        for domain in (d for d in domains if d.core == core):
            active = ' class="active-domain" open' if domain.id == active_domain else ""
            objectives = "\n".join(
                f'<li>{nav_link(root, lesson.id, f"{lesson.number} {lesson.title}", page, lesson=True)}</li>'
                for lesson in domain.lessons
            )
            overview = nav_link(root, domain.id, "Overview and domain quiz", page)
            items.append(
                f'<li><details data-domain="{domain.id}"{active}>'
                f'<summary><span>{domain.number} {escape(domain.title)}</span>'
                f'<small data-progress>0/{len(domain.lessons)}</small></summary>'
                f'<ul class="sub"><li>{overview}</li>\n{objectives}\n</ul></details></li>'
            )
    return "\n".join(items)


def blueprint(domains):
    rows = []
    for core in (1, 2):
        core_domains = [domain for domain in domains if domain.core == core]
        total = sum(len(domain.lessons) for domain in core_domains)
        segments = []
        for domain in core_domains:
            segments.append(
                f'<a class="seg" href="{link_to("", domain.id)}" '
                f'style="flex-grow:{domain.weight}" data-segment="{domain.id}">'
                f'<div class="fill"></div><b>{domain.weight}%</b><span>{escape(domain.title)}</span>'
                f'<small>0/{len(domain.lessons)} learned</small></a>'
            )
        group = ' c2' if core == 2 else ''
        rows.append(
            f'<div class="bprow{group}"><h3>Core {core} (220-120{core})'
            f'<small>{total} objectives</small></h3><div class="bpbar">'
            + "".join(segments) + "</div></div>"
        )
    return '<div class="bp" id="bp">' + "\n".join(rows) + '</div>'


def question_panel(heading, question_count):
    return (
        '<section class="quiz" id="quiz" aria-labelledby="quiz-title">'
        f'<div class="qbar"><h2 id="quiz-title">{escape(heading)}</h2>'
        '<div class="quiz-tools"><span class="score" role="status"></span>'
        '<button class="btn alt" type="button" data-reset-quiz>Try again</button></div></div>'
        f'<p class="note">{question_count} questions with explanations.</p>'
        '<div class="qs"></div></section>'
    )


def breadcrumbs(domain, root, lesson=None):
    core = f"Core {domain.core}"
    domain_title = f"{domain.number} {escape(domain.title)}"
    if lesson:
        tail = (
            f'<li><a href="{link_to(root, domain.id)}">{domain_title}</a></li>'
            f'<li aria-current="page">{lesson.number}</li>'
        )
    else:
        tail = f'<li aria-current="page">{domain_title}</li>'
    return (
        '<nav class="crumbs" aria-label="Breadcrumb"><ol>'
        f'<li><a href="{link_to(root, "home")}">Home</a></li><li>{core}</li>{tail}</ol></nav>'
    )


def lesson_navigation(root, previous, following):
    links = []
    if previous:
        links.append(
            f'<a rel="prev" href="{link_to(root, previous.id)}">'
            f'← {previous.number} {escape(previous.title)}</a>'
        )
    if following:
        links.append(
            f'<a rel="next" href="{link_to(root, following.id)}">'
            f'{following.number} {escape(following.title)} →</a>'
        )
    return '<nav class="pn" aria-label="Adjacent lessons">' + "".join(links) + "</nav>"


def render_lesson(domain, lesson, root, visuals, questions, neighbors):
    goal = GOAL.match(lesson.content)
    if not goal:
        raise ValueError(f"Missing goal for {lesson.id}")
    details = re.sub(r'<(/?)h([34])\b',
                     lambda m: f'<{m[1]}h{int(m[2])-1}', lesson.content[goal.end():])
    # For a single topic with many entries, index the individual terms or symptoms.
    heading = "h3" if details.count("<h2>") == 1 and "<h3>" in details else "h2"
    sections = []

    def anchor(match):
        title = match[1]
        target = f"part-{len(sections) + 1}"
        sections.append(f'<a href="#{target}">{title}</a>')
        return f'<{heading} id="{target}">{title}</{heading}>'

    details = re.sub(f"<{heading}>(.*?)</{heading}>", anchor, details)
    outline = ""
    if len(sections) > 1:
        outline = ('<details class="outline"><summary>In this lesson</summary>'
                   '<nav aria-label="Lesson sections">' + "".join(sections) + '</nav></details>')
    return (
        '<article class="view">\n' + breadcrumbs(domain, root, lesson) +
        f'<section class="obj" id="{lesson.id}">\n'
        f'<h1><span class="n">{lesson.number}</span> {escape(lesson.title)}</h1>\n'
        + goal[2] +
        '<div class="lesson-actions">' + outline +
        '<a href="#recall">Recall exercise</a>'
        f'<a href="#quiz">Quiz · {len(questions)} questions</a></div>\n'
        + visuals.render_diagram(lesson.id, root) +
        f'\n<div class="lesson-content">{details}</div>\n'
        f'<details class="exam-goal"><summary>Exam objective {lesson.number}</summary>{goal[1]}</details>'
        f'<label class="done"><input type="checkbox" data-learn="{lesson.id}"> '
        'I know this objective</label>\n</section>\n'
        + question_panel("Lesson quiz", len(questions)) +
        lesson_navigation(root, *neighbors) + "\n</article>"
    )


def render_domain(domain, root):
    lessons = "\n".join(
        f'<li><a href="{link_to(root, lesson.id)}" data-lesson-link="{lesson.id}">'
        f'<b>{lesson.number}</b>{escape(lesson.title)}</a></li>'
        for lesson in domain.lessons
    )
    return (
        '<article class="view">\n' + breadcrumbs(domain, root) +
        f'<header class="dhead"><h1>{domain.number} {escape(domain.title)}</h1>'
        f'<p>Core {domain.core} (220-120{domain.core}) · {domain.weight}% of the exam</p></header>'
        f'<h2>Lessons</h2><ol class="dtoc">\n{lessons}\n</ol>'
        '<div class="domain-actions"><a href="#quiz">Jump to domain quiz</a></div>\n'
        + question_panel("Domain quiz", len(domain.questions)) + "\n</article>"
    )


def json_for_html(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def build():
    domains = [read_domain(domain_id) for domain_id in ORDER]
    lessons = [lesson for domain in domains for lesson in domain.lessons]
    positions = {lesson.id: index for index, lesson in enumerate(lessons)}
    lesson_ids = set(positions)
    domain_ids = {domain.id for domain in domains}
    if len(lesson_ids) != len(lessons):
        raise ValueError("Duplicate objective IDs")
    routes = lesson_ids | domain_ids | set(UTILITIES)
    visuals = Visuals()
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    (ROOT / "learn").mkdir(exist_ok=True)
    search = []

    def relocate_links(html, root):
        def route(match):
            target = match[1]
            if target in routes:
                return f'href="{link_to(root, target)}"'
            return match[0]
        return FRAGMENT.sub(route, html)

    def write_page(page, title, content, data=None, active_domain=None):
        path = Path(link_to("", page))
        root = "../" if path.parent != Path(".") else ""
        content = relocate_links(visuals.render_markers(content, root), root)
        payload = (
            f'<script id="page-data" type="application/json">{json_for_html(data)}</script>'
            if data is not None else ""
        )
        replacements = {
            "TITLE": escape(title), "ROOT": root, "PAGE": page,
            "NAV": navigation(domains, root, page, active_domain),
            "CONTENT": content, "PAGE_DATA": payload,
        }
        doc = re.sub(r'<!--(TITLE|ROOT|PAGE|NAV|CONTENT|PAGE_DATA)-->',
                     lambda match: replacements[match[1]], template)
        (ROOT / path).write_text(doc, encoding="utf-8")

    for domain in domains:
        write_page(domain.id, f"{domain.number} {domain.title} | CompTIA A+",
                   render_domain(domain, "../"), {"questions": domain.questions}, domain.id)
        for lesson in domain.lessons:
            index = positions[lesson.id]
            neighbors = (lessons[index-1] if index else None,
                         lessons[index+1] if index+1 < len(lessons) else None)
            questions = [q for q in domain.questions if q["topic"] == lesson.id]
            body = render_lesson(domain, lesson, "../", visuals, questions, neighbors)
            write_page(lesson.id, f"{lesson.number} {lesson.title} | CompTIA A+",
                       body, {"questions": questions}, domain.id)
            searchable = visuals.render_markers(lesson.content, "../")
            search.append({"id": lesson.id, "title": f"{lesson.number} {lesson.title}",
                           "domain": f"Core {domain.core} · {domain.title}",
                           "text": TextContent.extract(searchable)})

    def standalone(name):
        return (SOURCE / f"{name}.html").read_text(encoding="utf-8")

    home = standalone("home").replace('<div class="bp" id="bp"></div>', blueprint(domains))
    write_page("home", "CompTIA A+ study guide", home)
    exam = {core: [q for d in domains if d.core == core for q in d.questions] for core in (1, 2)}
    write_page("exam", "Practice sets | CompTIA A+", standalone("practice"), {"exam": exam})
    ports = json.loads((SOURCE / "ports.json").read_text(encoding="utf-8"))
    write_page("ports", "Ports drill | CompTIA A+", standalone("ports"), {"ports": ports})
    acronyms = [
        [field.strip() for field in line.split("|", 1)]
        for line in (ROOT / "acronyms.txt").read_text(encoding="utf-8").splitlines() if "|" in line
    ]
    write_page("acronyms", "Acronyms | CompTIA A+", standalone("acronyms"), {"acronyms": acronyms})
    (ROOT / "assets" / "search-index.js").write_text(
        f"window.studySearchIndex = {json_for_html(search)};\n", encoding="utf-8"
    )
    print(f"{len(lessons)} lesson pages, {len(domains)} domain pages, "
          f"{sum(len(domain.questions) for domain in domains)} questions, {len(acronyms)} acronyms")


if __name__ == "__main__":
    build()
