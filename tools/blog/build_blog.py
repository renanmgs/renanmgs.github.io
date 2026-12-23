"""Builds the Design Notes blog from Markdown posts.

    python tools/blog/build_blog.py            # published posts only
    python tools/blog/build_blog.py --drafts   # also builds posts marked draft: true

Reads   blog/posts/*.md              (one file per post, front matter + Markdown)
Writes  blog/index.html              (the list, with project and topic filters)
        blog/<slug>/index.html       (one page per post)
        index.html                   (the latest posts, between the BLOG:LATEST markers)

Standard library only: no install needed. The Markdown it understands is listed in
tools/blog/README.md.
"""

import html
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POSTS_DIR = ROOT / "blog" / "posts"
OUT_DIR = ROOT / "blog"
TEMPLATES = Path(__file__).resolve().parent / "templates"
SITE_URL = "https://renanmgs.github.io"

# Projects a post can belong to. Add a new one here when it gets its first post.
PROJECTS = {
    "morning-star": {"name": "The Morning Star", "short": "Morning Star"},
    "pulse-hero": {"name": "Pulse Hero", "short": "Pulse Hero"},
    "game-analysis": {"name": "Game Analysis", "short": "Game Analysis"},
}

LATEST_ON_HOME = 3
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# --------------------------------------------------------------------------- front matter

def parse_front_matter(text, path):
    if not text.startswith("---"):
        sys.exit(f"{path.name}: a post starts with a '---' front matter block")
    end = text.find("\n---", 3)
    if end < 0:
        sys.exit(f"{path.name}: the front matter block is not closed with '---'")
    meta = {}
    for line in text[3:end].strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            sys.exit(f"{path.name}: front matter line without ':' -> {line!r}")
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            value = [v.strip().strip("\"'") for v in value[1:-1].split(",") if v.strip()]
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    body = text[end + 4:].lstrip("\n")
    return meta, body


# --------------------------------------------------------------------------- markdown

def slugify(text):
    text = re.sub(r"<[^>]+>", "", text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def inline(text):
    """Escapes HTML, then applies code, images, links, bold and italics."""
    codes = []

    def keep_code(m):
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img src="\2" alt="\1" loading="lazy">', text)

    def link(m):
        label, url = m.group(1), m.group(2)
        external = url.startswith("http")
        extra = ' target="_blank" rel="noopener"' if external else ""
        return f'<a href="{url}"{extra}>{label}</a>'

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)
    return text


CALLOUT_LABELS = {"note": "Note", "rule": "Design rule", "number": "By the numbers",
                  "cost": "What it cost", "lesson": "Lesson"}


def markdown(body):
    """Converts the subset of Markdown documented in README.md. Returns (html, headings)."""
    lines = body.splitlines()
    out, headings = [], []
    i = 0
    para = []

    def flush_para():
        if para:
            out.append(f"<p>{inline(' '.join(s.strip() for s in para))}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            flush_para()
            i += 1
            continue

        # Fenced code
        if stripped.startswith("```"):
            flush_para()
            lang = stripped[3:].strip()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code))}</code></pre>")
            continue

        # Callout block  :::rule Optional title  ...  :::
        m = re.match(r"^:::\s*(\w+)\s*(.*)$", stripped)
        if m:
            flush_para()
            kind, title = m.group(1).lower(), m.group(2).strip()
            inner = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                inner.append(lines[i])
                i += 1
            i += 1
            label = title or CALLOUT_LABELS.get(kind, kind.title())
            inner_html, _ = markdown("\n".join(inner))
            out.append(f'<aside class="callout callout-{kind}"><div class="callout-label">'
                       f'{inline(label)}</div>{inner_html}</aside>')
            continue

        # Headings
        m = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if m:
            flush_para()
            level = len(m.group(1))
            text = inline(m.group(2))
            hid = slugify(m.group(2))
            if level == 2:
                headings.append((hid, text))
            out.append(f'<h{level} id="{hid}">{text}</h{level}>')
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            flush_para()
            out.append("<hr>")
            i += 1
            continue

        # Figure: an image alone on its line, with an optional caption line starting with '*'
        m = re.match(r'^!\[([^\]]*)\]\(([^)\s]+)\)$', stripped)
        if m:
            flush_para()
            alt, src = m.group(1), m.group(2)
            caption = ""
            if i + 1 < len(lines) and lines[i + 1].strip().startswith("*") and lines[i + 1].strip().endswith("*"):
                caption = lines[i + 1].strip()[1:-1]
                i += 1
            cap = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
            out.append(f'<figure><img src="{src}" alt="{html.escape(alt)}" loading="lazy">{cap}</figure>')
            i += 1
            continue

        # Blockquote (a last line starting with '—' becomes the attribution)
        if stripped.startswith(">"):
            flush_para()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip())
                i += 1
            cite = ""
            if quote and quote[-1].startswith(("—", "-- ")):
                cite = f"<cite>{inline(quote.pop().lstrip('—- ').strip())}</cite>"
            inner_html, _ = markdown("\n".join(quote))
            out.append(f"<blockquote>{inner_html}{cite}</blockquote>")
            continue

        # Lists
        m = re.match(r"^([-*]|\d+\.)\s+(.*)$", stripped)
        if m:
            flush_para()
            ordered = m.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                s = lines[i].strip()
                mm = re.match(r"^([-*]|\d+\.)\s+(.*)$", s)
                if mm:
                    items.append(mm.group(2))
                elif s and items and lines[i].startswith((" ", "\t")):
                    items[-1] += " " + s
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue

        para.append(line)
        i += 1

    flush_para()
    return "\n".join(out), headings


# --------------------------------------------------------------------------- posts

class Post:
    def __init__(self, path):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path)
        for key in ("title", "date", "project", "summary"):
            if key not in meta:
                sys.exit(f"{path.name}: front matter needs '{key}'")
        if meta["project"] not in PROJECTS:
            sys.exit(f"{path.name}: unknown project '{meta['project']}'. Known: {', '.join(PROJECTS)}")
        self.path = path
        self.meta = meta
        self.title = meta["title"]
        self.date = date.fromisoformat(meta["date"])
        self.project = meta["project"]
        self.topics = meta.get("topics", [])
        if isinstance(self.topics, str):
            self.topics = [self.topics]
        self.summary = meta["summary"]
        self.draft = str(meta.get("draft", "false")).lower() == "true"
        self.slug = meta.get("slug") or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        self.body_html, self.headings = markdown(body)
        words = len(re.findall(r"\w+", body))
        self.minutes = max(1, round(words / 220))

    @property
    def date_label(self):
        return f"{MONTHS[self.date.month - 1]} {self.date.day}, {self.date.year}"

    def asset(self, value, depth):
        """Paths in posts are written from the site root (assets/...); this makes them relative."""
        if not value or value.startswith(("http", "/", "#", "data:")):
            return value
        return "../" * depth + value


def fix_paths(fragment, depth):
    def repl(m):
        attr, value = m.group(1), m.group(2)
        if value.startswith(("http", "/", "#", "data:", "mailto:", "../")):
            return m.group(0)
        return f'{attr}="{"../" * depth}{value}"'
    return re.sub(r'(src|href)="([^"]+)"', repl, fragment)


def topic_chips(topics):
    """Chips on a post page, each linking to the blog list filtered by that topic."""
    return "".join(f'<a class="post-topic" href="../?topic={slugify(t)}">{html.escape(t)}</a>'
                   for t in topics)


def render(template, **values):
    text = (TEMPLATES / template).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    leftover = re.findall(r"\{\{\w+\}\}", text)
    if leftover:
        sys.exit(f"{template}: no value for {', '.join(sorted(set(leftover)))}")
    return text


def decision_card(post):
    rows = [("decision", "The decision"), ("why", "Why"), ("cost", "The trade-off")]
    cells = [f'<div class="decision-cell"><span class="decision-label">{label}</span>'
             f'<p>{inline(post.meta[key])}</p></div>' for key, label in rows if post.meta.get(key)]
    if not cells:
        return ""
    return f'<section class="decision-card" aria-label="Decision summary">{"".join(cells)}</section>'


def toc(post):
    if len(post.headings) < 3:
        return ""
    items = "".join(f'<li><a href="#{hid}">{text}</a></li>' for hid, text in post.headings)
    return f'<nav class="post-toc" aria-label="In this post"><span>In this post</span><ol>{items}</ol></nav>'


def card(post, depth, link_prefix):
    project = PROJECTS[post.project]
    cover = post.meta.get("cover", "")
    img = (f'<div class="post-card-image"><img src="{post.asset(cover, depth)}" '
           f'alt="{html.escape(post.meta.get("cover_alt", post.title))}" loading="lazy"></div>') if cover else ""
    topics = " ".join(slugify(t) for t in post.topics)
    draft = '<span class="post-draft">Draft</span>' if post.draft else ""
    chips = "".join(f"<span>{html.escape(t)}</span>" for t in post.topics)
    return (f'<article class="post-card" data-project="{post.project}" data-topics="{topics}">'
            f'<a class="post-card-link" href="{link_prefix}{post.slug}/">{img}'
            f'<div class="post-card-body"><div class="post-card-meta"><span class="post-project">'
            f'{html.escape(project["name"])}</span>{draft}<span>{post.date_label} · {post.minutes} min read</span></div>'
            f'<h3>{html.escape(post.title)}</h3><p>{html.escape(post.summary)}</p>'
            f'<div class="post-card-topics">{chips}</div></div></a></article>')


def build(include_drafts):
    posts = [Post(p) for p in sorted(POSTS_DIR.glob("*.md"))]
    skipped = [p for p in posts if p.draft and not include_drafts]
    posts = [p for p in posts if include_drafts or not p.draft]
    posts.sort(key=lambda p: (p.date, p.path.name), reverse=True)

    slugs = [p.slug for p in posts]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        sys.exit(f"two posts share the slug: {', '.join(dupes)}")

    # Remove pages of posts that no longer exist (or are drafts in this build)
    for folder in OUT_DIR.iterdir():
        if folder.is_dir() and folder.name != "posts" and (folder / "index.html").exists() \
                and folder.name not in slugs:
            shutil.rmtree(folder)

    for post in posts:
        project = PROJECTS[post.project]
        same = [p for p in posts if p.project == post.project and p is not post][:3]
        more = ""
        if same:
            more = ('<section class="post-more"><h2>More from ' + html.escape(project["name"]) + '</h2>'
                    '<div class="post-grid">' + "".join(card(p, 2, "../") for p in same) + "</div></section>")
        cover = post.meta.get("cover", "")
        cover_html = ""
        if cover:
            caption = post.meta.get("cover_caption", "")
            cap = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
            cover_html = (f'<figure class="post-cover"><img src="{post.asset(cover, 2)}" '
                          f'alt="{html.escape(post.meta.get("cover_alt", post.title))}">{cap}</figure>')
        page = render(
            "post.html",
            title=html.escape(post.title),
            summary=html.escape(post.summary, quote=True),
            url=f"{SITE_URL}/blog/{post.slug}/",
            og_image=f"{SITE_URL}/{cover}" if cover else f"{SITE_URL}/assets/images/profile.jpg",
            date_iso=post.date.isoformat(),
            date_label=post.date_label,
            minutes=post.minutes,
            project_name=html.escape(project["name"]),
            project_slug=post.project,
            topics=topic_chips(post.topics),
            draft_banner='<div class="post-draft-banner">Draft: not listed on the published blog.</div>'
            if post.draft else "",
            robots='<meta name="robots" content="noindex">' if post.draft else "",
            decision=decision_card(post),
            toc=toc(post),
            cover=cover_html,
            body=fix_paths(post.body_html, 2),
            more=more,
        )
        out = OUT_DIR / post.slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")

    # Index
    all_topics = sorted({t for p in posts for t in p.topics}, key=str.lower)
    used_projects = [k for k in PROJECTS if any(p.project == k for p in posts)]
    project_buttons = "".join(
        f'<button class="filter-chip" data-filter-project="{k}">{html.escape(PROJECTS[k]["name"])}</button>'
        for k in used_projects)
    topic_buttons = "".join(
        f'<button class="filter-chip" data-filter-topic="{slugify(t)}">{html.escape(t)}</button>'
        for t in all_topics)
    index = render(
        "index.html",
        count=len(posts),
        project_buttons=project_buttons,
        topic_buttons=topic_buttons,
        cards="".join(card(p, 1, "") for p in posts),
    )
    (OUT_DIR / "index.html").write_text(index, encoding="utf-8")

    # Latest posts on the home page
    home = ROOT / "index.html"
    text = home.read_text(encoding="utf-8")
    start, end = "<!-- BLOG:LATEST:START -->", "<!-- BLOG:LATEST:END -->"
    if start in text and end in text:
        latest = [p for p in posts if not p.draft][:LATEST_ON_HOME]
        cards = "\n".join(card(p, 0, "blog/") for p in latest)
        before, rest = text.split(start, 1)
        _, after = rest.split(end, 1)
        home.write_text(f"{before}{start}\n{cards}\n                {end}{after}", encoding="utf-8")
    else:
        print("index.html has no BLOG:LATEST markers: the home page was not updated")

    print(f"Built {len(posts)} post(s) into blog/")
    for p in posts:
        print(f"  {'[draft] ' if p.draft else ''}blog/{p.slug}/  ({p.minutes} min)")
    if skipped:
        print(f"Skipped {len(skipped)} draft(s): {', '.join(p.slug for p in skipped)}  (use --drafts to preview)")
    if include_drafts and any(p.draft for p in posts):
        print("Drafts are included in this build: run again without --drafts before publishing.")


if __name__ == "__main__":
    build("--drafts" in sys.argv)
