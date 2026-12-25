import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
PROJECTS_FILE = ROOT / "projects.json"
TEMPLATE_FILE = ROOT / "projects" / "project-template.html"
HOME_FILE = ROOT / "index.html"
OUTPUT_DIR = ROOT / "projects"
NAV_START = "<!-- PROJECT_NAV_START -->"
NAV_END = "<!-- PROJECT_NAV_END -->"
HOME_MEDIA_START = "<!-- HOME_MEDIA_START -->"
HOME_MEDIA_END = "<!-- HOME_MEDIA_END -->"

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEADING_PATTERN = re.compile(r"^(#{1,6})[ \t]+(.+?)\s*#*$")
LIST_PATTERN = re.compile(r"^\s*(?P<marker>[-*+]|\d+[.)])\s+(?P<text>.+)$")
INLINE_PATTERN = re.compile(
    r"(?P<media>!)?\[(?P<label>[^\]]*)\]\("
    r"(?P<target><[^>]+>|[^)\s]+)"
    r"(?:\s+(?P<quote>['\"])(?P<title>.*?)['\"])?\)"
    r"|`(?P<code>[^`]+)`"
    r"|\*\*(?P<strong>.+?)\*\*"
    r"|__(?P<strong_alt>.+?)__"
    r"|\*(?P<em>.+?)\*"
    r"|_(?P<em_alt>.+?)_"
)
VIDEO_TYPES = {
    ".mp4": "video/mp4",
    ".m4v": "video/mp4",
    ".webm": "video/webm",
    ".ogv": "video/ogg",
    ".ogg": "video/ogg",
}


def read_projects():
    data = json.loads(PROJECTS_FILE.read_text(encoding="utf-8"))
    projects = data.get("projects")
    if not isinstance(projects, list):
        raise ValueError("projects.json must contain a 'projects' list.")

    seen_slugs = set()
    for project in projects:
        slug = project.get("slug")
        title = project.get("title")
        if not isinstance(slug, str) or not SLUG_PATTERN.fullmatch(slug):
            raise ValueError(f"Invalid project slug: {slug!r}")
        if slug in seen_slugs:
            raise ValueError(f"Duplicate project slug: {slug}")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Project {slug} must have a title.")
        seen_slugs.add(slug)
    return projects


def navigation(projects, current_slug=None, project_pages=False):
    current = ' aria-current="page"' if current_slug is None else ""
    home_href = "../index.html" if project_pages else "index.html"
    project_prefix = "" if project_pages else "projects/"
    links = [f'<a class="nav-link" href="{home_href}"{current}>HOME</a>']
    for project in projects:
        current = ' aria-current="page"' if project["slug"] == current_slug else ""
        label = escape(project["title"].upper())
        slug = escape(project["slug"], quote=True)
        links.append(
            f'<a class="nav-link" href="{project_prefix}{slug}.html"{current}>{label}</a>'
        )
    return "\n".join(f"          {link}" for link in links)


def update_home_navigation(projects):
    document = HOME_FILE.read_text(encoding="utf-8")
    if document.count(NAV_START) != 1 or document.count(NAV_END) != 1:
        raise ValueError("index.html must contain one project navigation marker pair.")
    before, remainder = document.split(NAV_START, 1)
    _, after = remainder.split(NAV_END, 1)
    return f"{before}{NAV_START}\n{navigation(projects)}\n          {NAV_END}{after}"


def home_media_files():
    media_dir = ROOT / "contents" / "home"
    return sorted(
        (
            path.name
            for path in media_dir.iterdir()
            if path.is_file() and path.suffix.lower() in {".mp4", ".png"}
        ),
        key=str.casefold,
    )


def update_home_media(document, media_files):
    if document.count(HOME_MEDIA_START) != 1 or document.count(HOME_MEDIA_END) != 1:
        raise ValueError("index.html must contain one home media marker pair.")
    before, remainder = document.split(HOME_MEDIA_START, 1)
    _, after = remainder.split(HOME_MEDIA_END, 1)
    media_json = json.dumps(media_files).replace("<", "\\u003c")
    return (
        f"{before}{HOME_MEDIA_START}\n"
        f'    <script id="home-media-files" type="application/json">{media_json}</script>\n'
        f"    {HOME_MEDIA_END}{after}"
    )


def resolve_asset(target, slug):
    target = unquote(target.strip("<>"))
    if not target or target.startswith("/"):
        raise ValueError(f"Media paths must be relative to the project folder: {target!r}")

    project_dir = (ROOT / "contents" / slug).resolve()
    asset = (project_dir / target).resolve()
    try:
        relative_asset = asset.relative_to(project_dir)
    except ValueError as error:
        raise ValueError(f"Media path escapes project folder: {target!r}") from error
    if not asset.is_file():
        raise FileNotFoundError(f"Project media file does not exist: {asset}")

    site_path = Path("..") / "contents" / slug / relative_asset
    return quote(site_path.as_posix(), safe="/-._~")


def video_type(target):
    return VIDEO_TYPES.get(Path(unquote(target.strip("<>"))).suffix.lower())


def resolve_link(target, slug):
    target = target.strip("<>")
    parsed = urlsplit(target)
    if parsed.scheme:
        if parsed.scheme not in {"http", "https", "mailto"}:
            raise ValueError(f"Unsupported link scheme: {parsed.scheme}")
        return escape(target, quote=True)
    if target.startswith("#"):
        return escape(target, quote=True)
    return resolve_asset(target, slug)


def render_video(source, mime_type, caption=""):
    caption_html = f"<figcaption>{escape(caption)}</figcaption>" if caption else ""
    return (
        '<figure class="project-media">'
        f'<video autoplay loop muted playsinline preload="metadata">'
        f'<source src="{source}" type="{mime_type}">'
        "Your browser does not support embedded video."
        "</video>"
        f"{caption_html}</figure>"
    )


def render_inline(text, slug):
    pieces = []
    position = 0
    for match in INLINE_PATTERN.finditer(text):
        pieces.append(escape(text[position:match.start()]))
        if match.group("code") is not None:
            rendered = f"<code>{escape(match.group('code'))}</code>"
        elif match.group("strong") is not None or match.group("strong_alt") is not None:
            value = match.group("strong") or match.group("strong_alt")
            rendered = f"<strong>{escape(value)}</strong>"
        elif match.group("em") is not None or match.group("em_alt") is not None:
            value = match.group("em") or match.group("em_alt")
            rendered = f"<em>{escape(value)}</em>"
        else:
            label = match.group("label")
            target = match.group("target")
            if match.group("media"):
                source = resolve_asset(target, slug)
                mime_type = video_type(target)
                if mime_type:
                    rendered = (
                        f'<video class="project-inline-video" autoplay loop muted playsinline '
                        f'preload="metadata"><source src="{source}" type="{mime_type}">'
                        "Your browser does not support embedded video.</video>"
                    )
                else:
                    rendered = (
                        f'<img src="{source}" alt="{escape(label, quote=True)}" '
                        'loading="lazy">'
                    )
            else:
                href = resolve_link(target, slug)
                title = match.group("title")
                title_attr = f' title="{escape(title, quote=True)}"' if title else ""
                rendered = f'<a href="{href}"{title_attr}>{escape(label)}</a>'
        pieces.append(rendered)
        position = match.end()
    pieces.append(escape(text[position:]))
    return "".join(pieces)


def render_media_block(line, slug):
    match = INLINE_PATTERN.fullmatch(line)
    if not match or match.group("label") is None:
        return None

    target = match.group("target")
    label = match.group("label")
    mime_type = video_type(target)
    if mime_type:
        source = resolve_asset(target, slug)
        return render_video(source, mime_type, label)
    if match.group("media"):
        source = resolve_asset(target, slug)
        caption = f"<figcaption>{escape(label)}</figcaption>" if label else ""
        return (
            '<figure class="project-media">'
            f'<img src="{source}" alt="{escape(label, quote=True)}" loading="lazy">'
            f"{caption}</figure>"
        )
    return None


def render_markdown(markdown, slug):
    lines = markdown.splitlines()
    blocks = []
    index = 0

    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue

        heading = HEADING_PATTERN.match(line)
        if heading:
            level = len(heading.group(1))
            text = render_inline(heading.group(2), slug)
            blocks.append(f"<h{level}>{text}</h{level}>")
            index += 1
            continue

        list_item = LIST_PATTERN.match(lines[index])
        if list_item:
            ordered = list_item.group("marker")[0].isdigit()
            tag = "ol" if ordered else "ul"
            items = []
            while index < len(lines):
                item = LIST_PATTERN.match(lines[index])
                if not item or item.group("marker")[0].isdigit() != ordered:
                    break
                items.append(f"<li>{render_inline(item.group('text'), slug)}</li>")
                index += 1
            blocks.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue

        media = render_media_block(line, slug)
        if media is not None:
            blocks.append(media)
            index += 1
            continue

        paragraph = [line]
        index += 1
        while index < len(lines):
            next_line = lines[index].strip()
            if (
                not next_line
                or HEADING_PATTERN.match(next_line)
                or LIST_PATTERN.match(lines[index])
                or render_media_block(next_line, slug) is not None
            ):
                break
            paragraph.append(next_line)
            index += 1
        blocks.append(f"<p>{render_inline(' '.join(paragraph), slug)}</p>")

    return "\n".join(blocks)


def build():
    projects = read_projects()
    template = TEMPLATE_FILE.read_text(encoding="utf-8")
    expected_placeholders = {
        "{{PAGE_TITLE}}": 1,
        "{{NAVIGATION}}": 1,
        "{{CONTENT}}": 1,
    }
    for token, expected_count in expected_placeholders.items():
        if template.count(token) != expected_count:
            raise ValueError(
                f"Template must contain {expected_count} {token} placeholder(s)."
            )

    for project in projects:
        slug = project["slug"]
        title = project["title"]
        markdown_file = ROOT / "contents" / slug / "project.md"
        if not markdown_file.is_file():
            raise FileNotFoundError(f"Project Markdown file does not exist: {markdown_file}")
        page_title = f"{title} | Nadav’s Portfolio"
        html = template.replace("{{PAGE_TITLE}}", escape(page_title))
        html = html.replace(
            "{{NAVIGATION}}", navigation(projects, slug, project_pages=True)
        )
        html = html.replace(
            "{{CONTENT}}",
            render_markdown(markdown_file.read_text(encoding="utf-8"), slug),
        )
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUTPUT_DIR / f"{slug}.html").write_text(html, encoding="utf-8")
        print(f"Generated projects/{slug}.html")

    home_document = update_home_navigation(projects)
    home_document = update_home_media(home_document, home_media_files())
    HOME_FILE.write_text(home_document, encoding="utf-8")
    print("Updated project navigation and home media in index.html")


if __name__ == "__main__":
    build()
