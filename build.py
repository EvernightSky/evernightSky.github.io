#!/usr/bin/env python3
"""Build the EvernightSky static site.

Usage:  python build.py            (also checks that static assets exist)
        python build.py --allow-missing-assets

Sources of truth:
  content/site.json                 name, GitHub/contact, domain, dates
  content/downloads/<slug>/meta.json one downloadable kit (plus body.html)
  content/notes/<slug>/meta.json    one night note (plus body.html)
  templates/*.html                  page skeletons with {{tokens}}

The generated pages are written next to this file (index.html, notes/,
about/, downloads/, 404.html ...).  No third-party packages are needed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import re
import sys
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"

TOKEN_RE = re.compile(r"\{\{(\w+)\}\}")


def read_json(path: Path):
    return json.loads(path.read_text("utf-8"))


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def indent(text: str, spaces: int = 4) -> str:
    pad = " " * spaces
    return "\n".join(pad + line if line.strip() else line for line in text.splitlines())


SITE = read_json(CONTENT / "site.json")
BASE = SITE.get("base", "").strip()
if BASE and not BASE.startswith("/"):
    BASE = "/" + BASE
BASE = BASE.rstrip("/")
ORIGIN = SITE["url"].rstrip("/")
GITHUB_URL = SITE["github"]
GITHUB_HANDLE = SITE["github_handle"]
CONTACT_URL = SITE["contact_url"]
CONTACT_LABEL = SITE["contact_label"]
CONTACT_NOTE = SITE["contact_note"]
UPDATED = SITE["updated"]
UPDATED_DISPLAY = SITE["updated_display"]


def abs_url(path: str) -> str:
    """Absolute URL from a site-root path such as '/about/'."""
    return ORIGIN + BASE + path


def href(path: str) -> str:
    """Site-root href (works when served from a sub-folder via site.base)."""
    return BASE + path


# --------------------------------------------------------------------------
# Content
# --------------------------------------------------------------------------

def load_entries(kind: str):
    out = []
    folder = CONTENT / kind
    if folder.is_dir():
        for entry_dir in sorted(p for p in folder.iterdir() if p.is_dir()):
            meta_path = entry_dir / "meta.json"
            body_path = entry_dir / "body.html"
            if not meta_path.exists():
                continue
            entry = read_json(meta_path)
            # Body HTML is author-owned; allow the lightweight {{base}} token
            # there too so links keep working under a sub-path deployment.
            body_text = body_path.read_text("utf-8") if body_path.exists() else ""
            entry["body"] = body_text.replace("{{base}}", BASE)
            if kind == "works":
                sp = entry_dir / "specimen.html"
                entry["specimen"] = (sp.read_text("utf-8").replace("{{base}}", BASE) if sp.exists() else "")
            entry["_dir"] = entry_dir.name
            entry.setdefault("slug", entry_dir.name)
            out.append(entry)
    return out


NOTES = sorted(load_entries("notes"), key=lambda e: (e.get("order", 0), e["slug"]))
DOWNLOADS = sorted(load_entries("downloads"), key=lambda e: (e.get("order", 0), e["slug"]))
for _seq in (NOTES, DOWNLOADS):
    for _e in _seq:
        _e.setdefault("number", "")


TEMPLATES_TEXT = {p.stem: p.read_text("utf-8") for p in TEMPLATES.glob("*.html") if p.is_file()}


def render(template_name: str, context: dict) -> str:
    text = TEMPLATES_TEXT[template_name]

    def swap(match):
        key = match.group(1)
        if key not in context:
            raise KeyError("Missing template token {{%s}} in %s.html" % (key, template_name))
        return str(context[key])

    return TOKEN_RE.sub(swap, text)


# --------------------------------------------------------------------------
# Shared chrome: header, footer, atmosphere, theme boot script
# --------------------------------------------------------------------------

PRELOAD = "\n".join([
    '<link rel="preload" href="%s/assets/fonts/noto-serif-sc-600.woff2" as="font" type="font/woff2" crossorigin>' % BASE,
    '<link rel="preload" href="%s/assets/fonts/noto-sans-sc-400.woff2" as="font" type="font/woff2" crossorigin>' % BASE,
])

BOOT_SCRIPT = (
    "(function(){var d=document.documentElement;d.classList.add('js');"
    "try{var t=localStorage.getItem('es-theme');"
    "if(t==='light'||t==='night'){d.dataset.theme=t;}}catch(e){}})();"
)

ATMOSPHERE = '<div class="atmosphere" aria-hidden="true"><canvas class="atmosphere__stars"></canvas></div>'

BRAND_MARK = (
    '<svg class="brand__mark" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<circle cx="12" cy="12" r="11" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width=".8"/>'
    '<path fill="currentColor" d="M12 1.4C13 6.8 17.2 11 22.6 12 17.2 13 13 17.2 12 22.6 11 17.2 6.8 13 1.4 12 6.8 11 11 6.8 12 1.4Z"/>'
    '</svg>'
)
GITHUB_ICON = (
    '<svg class="github-mark" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<circle cx="12" cy="5" r="2.2" fill="none" stroke="currentColor" stroke-width="1.4"/>'
    '<circle cx="5" cy="18" r="2.2" fill="none" stroke="currentColor" stroke-width="1.4"/>'
    '<circle cx="19" cy="18" r="2.2" fill="none" stroke="currentColor" stroke-width="1.4"/>'
    '<path d="M12 7.2v4.2M12 11.4 5 15.8M12 11.4l7 4.4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'
    '</svg>'
)

MOON_ICON = (
    '<svg class="theme-toggle__icon theme-toggle__icon--moon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<path d="M20.2 14.3A8.3 8.3 0 0 1 9.7 3.8 8.6 8.6 0 1 0 20.2 14.3Z" fill="none" stroke="currentColor" '
    'stroke-width="1.4" stroke-linejoin="round"/></svg>'
)
SUN_ICON = (
    '<svg class="theme-toggle__icon theme-toggle__icon--sun" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<circle cx="12" cy="12" r="4.1" fill="none" stroke="currentColor" stroke-width="1.4"/>'
    '<path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4 7 7M17 17l1.6 1.6M18.6 5.4 17 7M7 17l-1.6 1.6" '
    'fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>'
)

NAV_ITEMS = (
    ("notes", "夜航手记", "NOTES", href("/#notes")),
    ("downloads", "观测档案", "DOWNLOADS", href("/#work")),
    ("about", "关于", "ABOUT", href("/about/")),
)


def theme_toggle():
    return ('<button class="theme-toggle" type="button" data-theme-toggle '
            'aria-label="切换深浅色主题" title="切换深浅色主题">%s%s</button>' % (MOON_ICON, SUN_ICON))


def stage_tabs():
    """The three-way tab bar shown only below the desktop breakpoint."""
    items = [("info", "观测者", "INFO"), ("notes", "夜航手记", "NOTES"), ("work", "观测档案", "FILES")]
    out = []
    for key, label, en in items:
        current = ' aria-current="location"' if key == "info" else ''
        out.append('<a href="#%s" data-stage-link="%s"%s><span>%s</span><small lang="en" aria-hidden="true">%s</small></a>'
                   % (key, key, current, label, en))
    return "\n".join(out)


def header(active):
    links = []
    for key, label, en, url in NAV_ITEMS:
        cls = ' class="is-active"' if key == active else ""
        links.append(
            '<a href="%s"%s>%s<span class="site-nav__en" lang="en" aria-hidden="true">%s</span></a>'
            % (url, cls, label, en)
        )
    return (
        '<header class="site-header wrap">\n'
        '  <a class="brand" href="%s/" aria-label="长夜临空 EVERNIGHTSKY — 回到首页">%s'
        '<span class="brand__name">%s</span>'
        '<span class="brand__latin" lang="en">EVERNIGHTSKY</span></a>\n'
        '  <div class="site-header__right">\n'
        '    <nav class="site-nav" aria-label="主导航">\n      %s\n    </nav>\n'
        '    %s\n'
        '  </div>\n'
        '</header>'
        % (BASE, BRAND_MARK, SITE["name"], "\n      ".join(links), theme_toggle())
    )


def footer():
    year = str(dt.date.today().year)
    return (
        '<footer class="site-footer">\n  <div class="wrap">\n'
        '    <div class="site-footer__top">\n'
        '      <div>\n'
        '        <p class="site-footer__word">长夜临空<span class="site-footer__star" aria-hidden="true">✦</span></p>\n'
        '        <p class="site-footer__en" lang="en">EVERNIGHTSKY — THE NIGHT LOG</p>\n'
        '        <p class="site-footer__tag">一个上海高二学生的观测手记。<br>写着网页和排版，也放着做完的小工具。</p>\n'
        '      </div>\n'
        '      <div>\n'
        '        <p class="site-footer__label">INDEX / 目录</p>\n'
        '        <nav class="site-footer__nav" aria-label="页脚导航">'
        '<a href="%s/#notes">夜航手记</a><a href="%s/#work">观测档案</a><a href="%s/about/">本站说明</a>'
        '<a href="%s/feed.xml">RSS 订阅</a></nav>\n'
        '      </div>\n'
        '      <div>\n'
        '        <p class="site-footer__label">ELSEWHERE / 在外</p>\n'
        '        <a class="site-footer__mail" href="%s" target="_blank" rel="noopener noreferrer">%s <span aria-hidden="true">↗</span></a>\n'
        '        <p class="site-footer__note">%s</p>\n'
        '        <a class="site-footer__me" href="%s" target="_blank" rel="me noopener noreferrer">%s<span>GitHub %s</span></a>\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="site-footer__bottom">\n'
        '      <p>© <span data-current-year>%s</span> 长夜临空 · EvernightSky</p>\n'
        '      <p><span>纯静态手写页面，没有跟踪脚本。</span> <a href="#main">回到顶部 ↑</a></p>\n'
        '    </div>\n'
        '  </div>\n'
        '</footer>'
        % (BASE, BASE, BASE, BASE, CONTACT_URL, esc(CONTACT_LABEL), esc(CONTACT_NOTE),
           GITHUB_URL, GITHUB_ICON, esc(GITHUB_HANDLE), year)
    )


def base_context(active):
    if active == "home":
        # The front page is the logbook itself: three columns, no site chrome.
        return {"base": BASE, "boot_script": BOOT_SCRIPT, "preload": PRELOAD,
                "atmosphere": ATMOSPHERE, "header": "", "footer": "", "body_class": ""}
    return {
        "base": BASE,
        "boot_script": BOOT_SCRIPT,
        "preload": PRELOAD,
        "atmosphere": ATMOSPHERE,
        "header": header(active),
        "footer": footer(),
        "body_class": "",
    }


def full_page(template_name, context, active, page_title, meta_description, head_extra, body_class=""):
    ctx = base_context(active)
    ctx.update({
        "page_title": page_title,
        "meta_description": meta_description,
        "head_extra": head_extra,
        "body_class": body_class,
    })
    inner_context = dict(context)
    inner_context["base"] = BASE
    ctx["main"] = render(template_name, inner_context)
    return render("base", ctx)


# --------------------------------------------------------------------------
# Open Graph / meta / JSON-LD
# --------------------------------------------------------------------------

def jsonld_tags(data):
    if not data:
        return ""
    items = data if isinstance(data, list) else [data]
    out = []
    for item in items:
        raw = json.dumps(item, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        out.append('<script type="application/ld+json">%s</script>' % raw)
    return "\n".join(out)


def head_extra(*, og_title, og_description, og_image, og_image_alt, canonical=None, og_url=None,
               og_type="website", robots=None, article_published=None, jsonld=None):
    tags = []
    if canonical:
        tags.append('<link rel="canonical" href="%s">' % esc(canonical))
    if robots:
        tags.append('<meta name="robots" content="%s">' % esc(robots))
    props = [
        ("og:site_name", "夜航观测手记 · EvernightSky"),
        ("og:locale", "zh_CN"),
        ("og:type", og_type),
        ("og:title", og_title),
        ("og:description", og_description),
    ]
    url_for_og = canonical or og_url
    if url_for_og:
        props.append(("og:url", url_for_og))
    props.extend([
        ("og:image", abs_url("/" + og_image.lstrip("/"))),
        ("og:image:type", "image/jpeg"),
        ("og:image:width", "1200"),
        ("og:image:height", "630"),
        ("og:image:alt", og_image_alt),
    ])
    if article_published:
        props.append(("article:published_time", article_published))
    for key, value in props:
        tags.append('<meta property="%s" content="%s">' % (key, esc(value)))
    tags.append('<meta name="twitter:card" content="summary_large_image">')
    tags.append('<meta name="twitter:title" content="%s">' % esc(og_title))
    tags.append('<meta name="twitter:description" content="%s">' % esc(og_description))
    tags.append('<meta name="twitter:image" content="%s">' % esc(abs_url("/" + og_image.lstrip("/"))))
    if jsonld:
        tags.append(jsonld_tags(jsonld))
    return "\n".join(tags)


PERSON_ID = abs_url("/about/#person")


def person_ld(include_address=False):
    person = {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": SITE["name"],
        "alternateName": SITE["latin"],
        "url": abs_url("/about/"),
        "description": "长夜临空（EvernightSky），上海的高二学生。写夜航手记，也做一点网页和小工具。",
        "knowsLanguage": "zh-CN",
    }
    if include_address:
        person["address"] = {"@type": "PostalAddress", "addressLocality": "上海", "addressCountry": "CN"}
    return person


def breadcrumb_ld(crumbs):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": url}
            for i, (name, url) in enumerate(crumbs, 1)
        ],
    }


# --------------------------------------------------------------------------
# Hand-built SVG: the compact star map, note covers and the kit diagram
# --------------------------------------------------------------------------

def sparkle_d(cx, cy, r):
    k = r * 0.16
    return ("M%.2f %.2f Q%.2f %.2f %.2f %.2f Q%.2f %.2f %.2f %.2f "
            "Q%.2f %.2f %.2f %.2f Q%.2f %.2f %.2f %.2f Z") % (
        cx, cy - r, cx + k, cy - k, cx + r, cy,
        cx + k, cy + k, cx, cy + r,
        cx - k, cy + k, cx - r, cy,
        cx - k, cy - k, cx, cy - r)


def chart_svg(base):
    """A small, original star chart: three stars are links to the three desks."""
    cx, cy = 200, 176
    ticks = []
    for i in range(72):
        ang = math.radians(i * 5 - 90)
        major = i % 6 == 0
        r_in = 157 if major else 162
        r_out = 168 if major else 165
        x1, y1 = cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)
        x2, y2 = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)
        cls = "chart__tick chart__tick--major" if major else "chart__tick"
        ticks.append('<line class="%s" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (cls, x1, y1, x2, y2))

    scatter = [(33, 76), (66, 43), (121, 31), (310, 33), (352, 54), (371, 134),
               (364, 245), (331, 309), (267, 331), (63, 313), (30, 234), (53, 168),
               (138, 166), (240, 190), (311, 205), (158, 316), (182, 80), (350, 191)]
    stars = "".join(
        '<circle class="chart__spark%s" cx="%d" cy="%d" r="%.1f"/>'
        % (" chart__spark--dim" if i % 4 else "", x, y, 1.2 if i % 2 else 1.7)
        for i, (x, y) in enumerate(scatter)
    )

    items = [
        ("notes", 87, 255, "01 手记", "#notes", "夜航手记：%d 篇设计手记" % len(NOTES),
         "01 手记 → 夜航手记，两篇设计手记"),
        ("work", 300, 86, "02 档案", "#work", "观测档案：中二节奏 B30 成绩图生成器",
         "02 档案 → 下载 CHUNITHM B30 成绩图生成器"),
        ("about", 297, 267, "03 关于", base + "/about/", "关于长夜临空，和这个站",
         "03 关于 → 名字、近况和联系"),
    ]
    # Small ink plates sit behind the labels so the rings and the constellation
    # line never cut through the words. Each rectangle covers the label at
    # both its 20px desktop size and its 22px narrow-screen size, with padding.
    label_plates = {
        "notes": ("40", "262.5", "94", "38"),
        "work": ("252", "93.5", "96", "36.5"),
        "about": ("250", "275", "94", "35.5"),
    }
    links = []
    for slug, x, y, label, url, aria, hint in items:
        px, py, pw, ph = label_plates[slug]
        links.append(
            '<a class="chart__star" href="%s" aria-label="%s — %s" data-chart-hint="%s">'
            '<circle class="chart__star-hit" cx="%d" cy="%d" r="31"/>'
            '<circle class="chart__star-focus" cx="%d" cy="%d" r="23"/>'
            '<circle class="chart__star-halo" cx="%d" cy="%d" r="17"/>'
            '<path class="chart__star-core" d="%s"/>'
            '<rect class="chart__label-plate" x="%s" y="%s" width="%s" height="%s" rx="2"/>'
            '<text class="chart__star-label" x="%d" y="%d" text-anchor="middle">%s</text>'
            '</a>'
            % (url, esc(label), esc(aria), esc(hint), x, y, x, y, x, y, sparkle_d(x, y, 7.5), px, py, pw, ph, x, y + 33, esc(label))
        )

    return (
        '<nav class="chart chart--compact" aria-label="星图导航">\n'
        '  <svg class="chart__svg" viewBox="0 0 400 354" role="group" aria-label="夜航星图：三颗编号星分别通向夜航手记、观测档案与本站说明。">\n'
        '    <title>夜航星图：三颗星，三个去处</title>\n'
        '    <g class="chart__rotor" aria-hidden="true">\n'
        '      <circle class="chart__ring" cx="200" cy="176" r="154"/>\n'
        '      <circle class="chart__ring chart__ring--dashed" cx="200" cy="176" r="121"/>\n'
        '      <circle class="chart__ring chart__ring--inner" cx="200" cy="176" r="80"/>\n'
        '      <g>%s</g>\n'
        '      <path class="chart__cardinal-tick" d="M200 5v18M371 176h-18M200 347v-18M29 176h18"/>\n'
        '    </g>\n'
        '    <g aria-hidden="true">\n'
        '      <path class="chart__axis" d="M200 31V321M40 176H360"/>\n'
        '      <path class="chart__constellation" d="M87 255 300 86 297 267Z"/>\n'
        '      <circle class="chart__center" cx="200" cy="176" r="3"/>\n'
        '      <circle class="chart__center" cx="200" cy="176" r="14" fill="none"/>\n'
         '      %s\n'
         '    </g>\n'
         '    <g>\n'
         '      <rect class="chart__coord-plate" x="12" y="1" width="202" height="29.5" rx="2"/>\n'
         '      <rect class="chart__coord-plate" x="219.5" y="1" width="169" height="29.5" rx="2"/>\n'
         '      <text class="chart__coord" x="16" y="22">31.23°N · 121.47°E</text>\n'
         '      <text class="chart__coord" x="384" y="22" text-anchor="end">FIELD MAP / 001</text>\n'
         '    </g>\n'
         '    %s\n'
        '  </svg>\n'
        '  <p class="chart__cap"><span>FIG. 01 — THREE STARS</span><span class="chart__cap-label">点一颗星出发；悬停或聚焦看提示 ↘</span></p>\n'
        '</nav>'
        % ("\n        ".join(ticks), stars, "\n    ".join(links))
    )


def note_cover_svg(n):
    """Original card illustration for a note. Decorative: the link label carries the meaning."""
    kind = n.get("cover", "columns")
    if kind == "columns":
        return (
            '<svg class="note-cover" viewBox="0 0 240 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            '<rect class="note-cover__field" width="240" height="240"/>'
            '<path class="note-cover__grid" d="M80 0V240M160 0V240M0 36H240M0 204H240"/>'
            '<text class="note-cover__mono" x="14" y="24">N—01 / THREE COLUMNS</text>'
            '<circle class="note-cover__ring" cx="40" cy="82" r="18"/>'
            '<path class="note-cover__star" d="%s"/>'
            '<path class="note-cover__line" d="M18 119h44M18 131h30M18 150h44M18 162h24"/>'
            '<rect class="note-cover__panel" x="92" y="54" width="56" height="52" rx="4"/>'
            '<path class="note-cover__accent-line" d="M101 67h20M101 77h35M101 88h27"/>'
            '<rect class="note-cover__panel" x="92" y="115" width="56" height="63" rx="4"/>'
            '<path class="note-cover__accent-line" d="M101 129h22M101 140h38M101 151h30"/>'
            '<path class="note-cover__line" d="M101 162h15"/>'
            '<circle class="note-cover__ring" cx="199" cy="96" r="31"/>'
            '<circle class="note-cover__ring note-cover__ring--dashed" cx="199" cy="96" r="22"/>'
            '<path class="note-cover__star" d="%s"/>'
            '<path class="note-cover__line" d="M176 150h46M176 161h28"/>'
            '<rect class="note-cover__chip" x="176" y="173" width="47" height="8" rx="1"/>'
            '<text class="note-cover__mono" x="14" y="227">NIGHT LOG / STUDY 01</text>'
            '<circle class="note-cover__dot" cx="224" cy="20" r="3"/>'
            '</svg>'
            % (sparkle_d(40, 82, 11), sparkle_d(199, 96, 19))
        )
    if kind == "scores":
        tiles = []
        for row, ty in enumerate((84, 131)):
            for col in range(5):
                tx = 24 + col * 38
                tiles.append('<rect class="note-cover__tile" x="%d" y="%d" width="32" height="40" rx="2"/>' % (tx, ty))
                tiles.append('<path class="note-cover__tile-accent" d="M%d %d h12"/>' % (tx + 4, ty + 7))
                tiles.append('<path class="note-cover__tile-line" d="M%d %d h19M%d %d h12"/>' % (tx + 4, ty + 19, tx + 4, ty + 28))
                tiles.append('<circle class="note-cover__tile-dot" cx="%d" cy="%d" r="1.8"/>' % (tx + 26, ty + 8))
        return (
            '<svg class="note-cover" viewBox="0 0 240 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            '<rect class="note-cover__field" width="240" height="240"/>'
            '<path class="note-cover__grid" d="M0 36H240M0 204H240"/>'
            '<text class="note-cover__mono" x="14" y="24">N—02 / RATING SHEET</text>'
            '<rect class="note-cover__sheet" x="14" y="52" width="212" height="132" rx="4"/>'
            '<text class="note-cover__sheet-title" x="24" y="74">BEST 30</text>'
            '<text class="note-cover__sheet-meta" x="216" y="74" text-anchor="end">LAYOUT</text>'
            + "".join(tiles) +
            '<path class="note-cover__line" d="M24 188h68M24 195h42"/>'
            '<circle class="note-cover__dot" cx="214" cy="190" r="8"/>'
            '<path class="note-cover__star" d="%s"/>'
            '<text class="note-cover__mono" x="14" y="227">B30 + NEW 20 / STUDY 02</text>'
            '</svg>' % sparkle_d(214, 190, 5)
        )
    return (
        '<svg class="note-cover" viewBox="0 0 240 240" aria-hidden="true" focusable="false">'
        '<rect class="note-cover__field" width="240" height="240"/>'
        '<circle class="note-cover__ring" cx="120" cy="112" r="56"/>'
        '<path class="note-cover__star" d="%s"/>'
        '<text class="note-cover__mono" x="14" y="227">NIGHT LOG</text>'
        '</svg>' % sparkle_d(120, 112, 31)
    )


def note_cards(notes, base):
    cards = []
    for n in notes:
        slug = n["slug"]
        cards.append(
            '<article class="log-card">\n'
            '  <a class="log-card__link" href="%s/notes/%s/">\n'
            '    <span class="log-card__cover%s" aria-hidden="true">%s</span>\n'
            '    <span class="log-card__body">\n'
            '      <span class="log-card__meta"><span class="log-card__no">%s</span><span>%s</span></span>\n'
            '      <h3 class="log-card__title" id="note-title-%s">%s</h3>\n'
            '      <span class="log-card__excerpt">%s</span>\n'
            '      <span class="log-card__foot"><span><time datetime="%s">%s</time> · %s 阅读</span>'
            '<span class="log-card__more">读这篇 <span aria-hidden="true">↗</span></span></span>\n'
            '    </span>\n'
            '  </a>\n'
            '</article>'
            % (base, slug, " log-card__cover--" + esc(n.get("cover", "")), note_cover_svg(n),
               esc(n.get("number", "")), esc(n.get("category", "")),
               esc(slug), esc(n["title"]), esc(n.get("excerpt", "")), esc(n["date_iso"]), esc(n["date"]),
               esc(n.get("reading", "")))
        )
    return "\n".join(cards)


def kit_plate_svg():
    """An abstract layout study for the score sheet. Deliberately not a software screenshot."""
    cards = []
    for ty in (42, 96):
        for col in range(5):
            tx = 184 + col * 73
            cards.append('<rect class="kp-card__bg" x="%d" y="%d" width="64" height="46" rx="2"/>' % (tx, ty))
            cards.append('<path class="kp-card__bar" d="M%d %d h64"/>' % (tx, ty + 2))
            cards.append('<path class="kp-card__line" d="M%d %d h18M%d %d h31M%d %d h23"/>' % (tx + 7, ty + 14, tx + 7, ty + 25, tx + 7, ty + 34))
            cards.append('<circle class="kp-card__dot" cx="%d" cy="%d" r="3"/>' % (tx + 52, ty + 14))
    return (
        '<svg class="kp-svg" viewBox="0 0 560 180" role="img" aria-label="成绩排版示意图：左侧写着 B30，右侧是五列成绩卡片和评分条。">'
        '<rect class="kp-field" x="1" y="1" width="558" height="178" rx="4"/>'
        '<path class="kp-rule" d="M172 24V150"/>'
        '<text class="kp-mono" x="24" y="27">CHUNITHM · RATING SHEET</text>'
        '<text class="kp-title" x="20" y="77">B30</text>'
        '<text class="kp-small" x="24" y="98">BEST 30 + NEW 20</text>'
        '<g class="kp-chips"><rect x="24" y="111" width="32" height="16" rx="2"/><rect x="62" y="111" width="44" height="16" rx="2"/><rect x="112" y="111" width="40" height="16" rx="2"/></g>'
        '<text class="kp-chip-text" x="32" y="122">B30</text>'
        '<text class="kp-chip-text" x="70" y="122">B50</text>'
        '<text class="kp-chip-text" x="119" y="122">NEXT</text>'
        '<text class="kp-mono kp-mono--dim" x="24" y="166">NOT A SCREENSHOT / STUDY</text>'
        '<text class="kp-mono kp-mono--dim" x="184" y="166">LAYOUT STUDY · ORIGINAL DRAWING</text>'
        '%s'
        '</svg>'
        % "".join(cards)
    )


def download_buttons(d, with_hash=False):
    out = []
    for item in d.get("downloads", []):
        btn = (
            '<a class="dl-btn" href="%s/assets/downloads/%s" download="%s">'
            '<span class="sr-only">下载</span>'
            '<span class="dl-btn__platform">%s</span>'
            '<span class="dl-btn__req">%s</span>'
            '<span class="dl-btn__format">%s</span>'
            '<span class="dl-btn__size">%s <span class="dl-btn__arrow" aria-hidden="true">↓</span></span>'
            '</a>'
            % (BASE, esc(item["file"]), esc(item["file"]), esc(item["platform"]),
               esc(item.get("req", "")), esc(item["format"]), esc(item["size"]))
        )
        if with_hash:
            tail = '<p class="kit-card__hash"><span>SHA-256</span> <code>%s</code></p></div>' % esc(item["sha256"])
            btn = '<div class="kit-card__download">' + btn + tail
        out.append(btn)
    return "\n".join(out)


def download_card(d):
    flags = "".join("<li>%s</li>" % esc(flag) for flag in d.get("flags", []))
    return (
        '<article class="kit-card" aria-labelledby="kit-title">\n'
        '  <div class="kit-card__top"><span>FIELD KIT — %s</span><span class="kit-card__ver">%s</span></div>\n'
        '  <h3 class="kit-card__title" id="kit-title">%s</h3>\n'
        '  <p class="kit-card__sub">%s <span lang="en">%s</span></p>\n'
        '  <figure class="kit-plate">%s<figcaption>成绩排版示意 · 原创绘制，不是软件截图</figcaption></figure>\n'
        '  <p class="kit-card__summary">%s</p>\n'
        '  <ul class="kit-card__flags" aria-label="功能标签">%s</ul>\n'
        '  <p class="kit-card__alert" role="note"><strong>Android 版是自签名 APK。</strong> 安装时可能提示发布者不明，请先核对下面的 SHA-256，再决定是否安装。</p>\n'
        '  <div class="kit-card__actions">\n%s\n  </div>\n'
        '  <p class="kit-card__fine">第三方非官方工具 · 请只用它整理和分享自己的成绩</p>\n'
        '  <a class="kit-card__more" href="%s/downloads/%s/"><span>安装步骤、数据来源与校验值</span> <span aria-hidden="true">↗</span></a>\n'
        '</article>'
        % (esc(d.get("number", "")), esc(d.get("version", "")), esc(d["title"]), esc(d.get("subtitle", "")),
           esc(d.get("package", "")), kit_plate_svg(), esc(d.get("home_summary", "")), flags,
           download_buttons(d, with_hash=True), BASE, esc(d["slug"]))
    )


def toc_html(body):
    entries = []
    for idx, m in enumerate(re.finditer(r'<h2\b([^>]*)>(.*?)</h2>', body, flags=re.S), 1):
        id_match = re.search(r'\bid="([^"]+)"', m.group(1))
        if not id_match:
            continue
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        entries.append(
            '<li><a href="#%s"><span class="toc__num">%02d</span><span>%s</span></a></li>'
            % (esc(id_match.group(1)), idx, esc(text))
        )
    if not entries:
        return ""
    return (
        '<nav class="toc" aria-label="本页目录">\n'
        '  <p class="toc__label"><span>IN THIS ENTRY</span>本页目录</p>\n'
        '  <ol class="toc__list">\n    %s\n  </ol>\n'
        '</nav>' % "\n    ".join(entries)
    )


def pager_html(entries, index, kind):
    parts = []
    folder = "work" if kind == "works" else kind
    if index > 0:
        prev = entries[index - 1]
        label = ("← 较新一篇 · " if kind == "notes" else "← 上一条记录 · ") + prev.get("number", "")
        parts.append(
            '<a class="pager-link" href="%s/%s/%s/"><span class="pager-link__label">%s</span>'
            '<span class="pager-link__title">%s</span></a>'
            % (BASE, folder, prev["slug"], esc(label), esc(prev["title"]))
        )
    if index < len(entries) - 1:
        nxt = entries[index + 1]
        label = (nxt.get("number", "") + " · 较早一篇 →") if kind == "notes" else (nxt.get("number", "") + " · 下一条记录 →")
        parts.append(
            '<a class="pager-link pager-link--next" href="%s/%s/%s/"><span class="pager-link__label">%s</span>'
            '<span class="pager-link__title">%s</span></a>'
            % (BASE, folder, nxt["slug"], esc(label), esc(nxt["title"]))
        )
    if not parts:
        return ""
    return "\n    ".join(parts)


# --------------------------------------------------------------------------
# Page builders
# --------------------------------------------------------------------------

def build_home():
    head = head_extra(
        og_title="长夜临空 EvernightSky — 夜航观测手记",
        og_description="上海高二学生长夜临空（EvernightSky）的个人站：读设计与制作手记，下载本地运行的 CHUNITHM B30 成绩图生成器。",
        og_image="assets/og/home.jpg",
        og_image_alt="深墨蓝夜色上的星图与「长夜临空」四个大字，橙色的四芒星标注着 EvernightSky。",
        canonical=abs_url("/"),
        og_url=abs_url("/"),
        jsonld=[
            {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "WebSite",
                        "@id": abs_url("/") + "#website",
                        "name": "夜航观测手记",
                        "alternateName": ["EvernightSky", "The Night Log"],
                        "url": abs_url("/"),
                        "description": SITE["description"],
                        "inLanguage": "zh-CN",
                        "author": {"@id": PERSON_ID},
                    },
                    person_ld(include_address=True),
                ],
            },
            breadcrumb_ld([("首页", abs_url("/"))]),
        ],
    )
    if not DOWNLOADS:
        raise RuntimeError("The home page needs at least one entry in content/downloads.")
    ctx = {
        "chart": chart_svg(BASE),
        "note_cards": note_cards(NOTES, BASE),
        "note_count": "%02d" % len(NOTES),
        "download_card": download_card(DOWNLOADS[0]),
        "stage_tabs": stage_tabs(),
        "theme_toggle": theme_toggle(),
        "brand_mark": BRAND_MARK,
        "name": SITE["name"],
        "latin": SITE["latin"],
        "year": str(dt.date.today().year),
        "github_url": GITHUB_URL,
        "github_handle": GITHUB_HANDLE,
        "github_icon": GITHUB_ICON,
    }
    return full_page(
        "home", ctx, "home",
        "长夜临空 EvernightSky｜夜航观测手记",
        SITE["description"],
        head, body_class="home-page",
    )


def build_download_pages():
    pages = {}
    for i, d in enumerate(DOWNLOADS):
        page_url = abs_url("/downloads/%s/" % d["slug"])
        head = head_extra(
            og_title="%s · %s" % (d["title"], d.get("subtitle", "")),
            og_description=d.get("seo_description", d.get("deck", "")),
            og_image=d["og_image"],
            og_image_alt="「%s」的下载分享图：深墨蓝底上的标题、简介和两个平台标签，右侧是一张原创的成绩卡排版示意。" % d["title"],
            canonical=page_url,
            og_type="article",
            article_published=None,
            jsonld=[
                {
                    "@context": "https://schema.org",
                    "@type": "SoftwareApplication",
                    "@id": page_url + "#software",
                    "name": "%s（%s）" % (d["title"], d.get("package", d["slug"])),
                    "alternateName": d.get("package", d["slug"]),
                    "url": page_url,
                    "description": d.get("seo_description", d.get("deck", "")),
                    "softwareVersion": d.get("version", "").lstrip("v"),
                    "applicationCategory": "UtilitiesApplication",
                    "operatingSystem": "Windows x64; Android 7.0+ (arm64-v8a)",
                    "inLanguage": "zh-CN",
                    "dateModified": UPDATED,
                    "featureList": d.get("flags", []),
                    "downloadUrl": [abs_url("/assets/downloads/" + item["file"]) for item in d.get("downloads", [])],
                    "author": {"@id": PERSON_ID},
                    "image": abs_url("/" + d["og_image"]),
                },
                breadcrumb_ld([("首页", abs_url("/")), ("观测档案", abs_url("/#work")), (d["title"], page_url)]),
            ],
        )
        facts = "\n".join(
            "<div><dt>%s</dt><dd>%s</dd></div>" % (esc(label), esc(value))
            for label, value in d.get("facts", [])
        )
        checksum_rows = "\n".join(
            '<div><dt>%s</dt><dd><code>%s</code></dd></div>' % (esc(item["file"]), esc(item["sha256"]))
            for item in d.get("downloads", [])
        )
        ctx = {
            "title": d["title"], "number": d.get("number", ""), "subtitle": d.get("subtitle", ""),
            "version": d.get("version", ""), "deck": d.get("deck", ""), "facts": facts,
            "downloads": download_buttons(d), "checksum_rows": checksum_rows,
            "toc": toc_html(d["body"]), "body": d["body"], "pager": pager_html(DOWNLOADS, i, "downloads"),
        }
        pages["downloads/%s/index.html" % d["slug"]] = full_page(
            "download", ctx, "downloads", d.get("seo_title", d["title"]),
            d.get("seo_description", d.get("deck", "")), head,
        )
    return pages


def build_note_pages():
    pages = {}
    ordered = sorted(NOTES, key=lambda e: e["date_iso"], reverse=True)
    for i, n in enumerate(ordered):
        page_url = abs_url("/notes/%s/" % n["slug"])
        head = head_extra(
            og_title=n["title"],
            og_description=n.get("seo_description", n.get("deck", "")),
            og_image=n["og_image"],
            og_image_alt="「%s」的分享图：深墨蓝底色上的手记标题、摘句，以及一枚写着 %s 的圆形夜航手记印章。" % (n["title"], n.get("number", "")),
            canonical=page_url,
            og_type="article",
            article_published=n.get("date_iso"),
            jsonld=[
                {
                    "@context": "https://schema.org",
                    "@type": "BlogPosting",
                    "@id": page_url + "#article",
                    "headline": n["title"],
                    "url": page_url,
                    "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
                    "description": n.get("seo_description", n.get("deck", "")),
                    "datePublished": n.get("date_iso"),
                    "dateModified": n.get("date_iso"),
                    "inLanguage": "zh-CN",
                    "author": {"@id": PERSON_ID},
                    "image": abs_url("/" + n["og_image"]),
                    "articleSection": n.get("category", ""),
                },
                breadcrumb_ld([("首页", abs_url("/")), ("夜航手记", abs_url("/#notes")), (n["title"], page_url)]),
            ],
        )
        num = re.sub(r"^N[—–-]\s*", "", n.get("number", ""))
        title_break = esc(n["title"]).replace("，", "，<br>")
        ctx = {
            "title": n["title"], "note_no": num, "category": n.get("category", ""),
            "title_break": title_break, "deck": n.get("deck", ""), "date_iso": n["date_iso"],
            "date": n["date"], "reading": n.get("reading", ""),
            "toc": toc_html(n["body"]), "body": n["body"], "pager": pager_html(ordered, i, "notes"),
        }
        pages["notes/%s/index.html" % n["slug"]] = full_page(
            "note", ctx, "notes", n.get("seo_title", n["title"]),
            n.get("seo_description", n.get("deck", "")), head,
        )
    return pages


def build_about():
    head = head_extra(
        og_title="关于这个站，不写自传 — 长夜临空 EvernightSky",
        og_description="长夜临空（EvernightSky）的个人站说明：这里现在有什么、怎样通过 GitHub Issues 联系，以及页面与图形的做法。",
        og_image="assets/og/about.jpg",
        og_image_alt="「关于这个站，不写自传」的分享图：暖纸色底上的标题，右侧是一枚带刻度的罗盘星图，下方写着坐标 31.23°N / 121.47°E · SHANGHAI。",
        canonical=abs_url("/about/"),
        jsonld=[
            {"@context": "https://schema.org", "@graph": [person_ld(include_address=True)]},
            breadcrumb_ld([("首页", abs_url("/")), ("本站说明", abs_url("/about/"))]),
        ],
    )
    ctx = {
        "updated": UPDATED, "updated_display": UPDATED_DISPLAY,
        "github_url": GITHUB_URL, "github_handle": GITHUB_HANDLE, "github_icon": GITHUB_ICON,
        "contact_url": CONTACT_URL, "contact_label": CONTACT_LABEL, "contact_note": CONTACT_NOTE,
    }
    return full_page(
        "about", ctx, "about",
        "关于这个站，不写自传｜长夜临空 EvernightSky",
        "长夜临空（EvernightSky）的个人站说明：这里现在有什么、怎样通过 GitHub Issues 联系，以及页面与图形的做法。",
        head,
    )


def build_404():
    head = head_extra(
        og_title="404 · 星图之外 — 长夜临空",
        og_description="你要找的页面不在这里。可能链接写错了，也可能它还在做。",
        og_image="assets/og/home.jpg",
        og_image_alt="夜航观测手记的星图与「长夜临空」标题。",
        og_url=abs_url("/404.html"),
        robots="noindex, follow",
    )
    return full_page(
        "404",
        {"base": BASE},
        None,
        "404 · 星图之外｜长夜临空",
        "你要找的页面不在这里。可能链接写错了，也可能它还在做。",
        head,
    )


# --------------------------------------------------------------------------
# Text feeds: sitemap.xml, feed.xml, robots.txt, site.webmanifest
# --------------------------------------------------------------------------

def build_sitemap():
    urls = [abs_url("/"), abs_url("/about/")]
    urls += [abs_url("/downloads/%s/" % d["slug"]) for d in DOWNLOADS]
    urls += [abs_url("/notes/%s/" % n["slug"]) for n in sorted(NOTES, key=lambda e: e["date_iso"], reverse=True)]
    rows = "\n".join(
        "  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (esc(u), UPDATED) for u in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % rows
    )


def rfc822(date_iso: str, hour: int = 12) -> str:
    day = dt.date.fromisoformat(date_iso)
    stamp = dt.datetime(day.year, day.month, day.day, hour, 0, tzinfo=dt.timezone(dt.timedelta(hours=8)))
    return format_datetime(stamp)


def build_feed():
    items = []
    for n in sorted(NOTES, key=lambda e: e["date_iso"], reverse=True):
        items.append(
            "    <item>\n"
            "      <title>%s</title>\n"
            "      <link>%s</link>\n"
            '      <guid isPermaLink="true">%s</guid>\n'
            "      <description>%s</description>\n"
            "      <pubDate>%s</pubDate>\n"
            "      <category>%s</category>\n"
            "    </item>"
            % (esc(n["title"]), esc(abs_url("/notes/%s/" % n["slug"])),
               esc(abs_url("/notes/%s/" % n["slug"])), esc(n.get("excerpt", "")),
               rfc822(n["date_iso"]), esc(n.get("category", "")))
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        '  <channel>\n'
        '    <title>夜航手记 · 长夜临空</title>\n'
        '    <link>%s</link>\n'
        '    <description>关于网页、排版，还有自己做小工具时遇到的事。</description>\n'
        '    <language>zh-CN</language>\n'
        '    <lastBuildDate>%s</lastBuildDate>\n'
        '    <atom:link href="%s" rel="self" type="application/rss+xml"/>\n'
        '%s\n'
        '  </channel>\n'
        '</rss>\n'
        % (esc(abs_url("/")), rfc822(UPDATED), esc(abs_url("/feed.xml")), "\n".join(items))
    )


def build_robots():
    return "User-agent: *\nAllow: /\n\nSitemap: %s\n" % abs_url("/sitemap.xml")


def build_manifest():
    manifest = {
        "name": "夜航观测手记 · EvernightSky",
        "short_name": "夜航手记",
        "description": SITE["description"],
        "lang": "zh-CN",
        "start_url": BASE + "/",
        "scope": BASE + "/",
        "display": "standalone",
        "background_color": "#070B15",
        "theme_color": "#070B15",
        "icons": [
            {"src": "assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        ],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


# --------------------------------------------------------------------------
# Write everything
# --------------------------------------------------------------------------

REQUIRED_STATIC = [
    "assets/css/site.css", "assets/css/nightlog.css", "assets/js/site.js", "assets/images/grain.png",
    "assets/fonts/noto-serif-sc-600.woff2", "assets/fonts/noto-sans-sc-400.woff2",
    "assets/fonts/noto-sans-sc-600.woff2", "assets/fonts/cormorant-garamond-italic-500.woff2",
    "assets/fonts/ibm-plex-mono-400.woff2", "assets/fonts/ibm-plex-mono-500.woff2",
    "assets/icons/favicon.svg", "assets/icons/favicon-32.png", "assets/icons/apple-touch-icon.png",
    "assets/icons/icon-192.png", "assets/icons/icon-512.png",
    "assets/og/home.jpg", "assets/og/about.jpg",
    "assets/og/download-chunithm-b30.jpg",
    "assets/downloads/chunithm-b30-win64.zip", "assets/downloads/chunithm-b30-android.apk",
]


def main():
    parser = argparse.ArgumentParser(description="Build the EvernightSky static site")
    parser.add_argument("--allow-missing-assets", action="store_true",
                        help="write HTML even when fonts/icons/OG images have not been generated yet")
    args = parser.parse_args()

    outputs = {}
    outputs["index.html"] = build_home()
    outputs.update(build_download_pages())
    outputs.update(build_note_pages())
    outputs["about/index.html"] = build_about()
    outputs["404.html"] = build_404()
    outputs["sitemap.xml"] = build_sitemap()
    outputs["feed.xml"] = build_feed()
    outputs["robots.txt"] = build_robots()
    outputs["site.webmanifest"] = build_manifest()

    unresolved = [rel for rel, text in outputs.items()
                  if rel.endswith((".html", ".xml")) and TOKEN_RE.search(text)]
    if unresolved:
        print("Unresolved template tokens in: " + ", ".join(unresolved), file=sys.stderr)
        return 1

    manifest_path = ROOT / ".build-manifest.json"
    previous = []
    if manifest_path.exists():
        try:
            previous = json.loads(manifest_path.read_text("utf-8")).get("files", [])
        except Exception:
            previous = []
    for rel in previous:
        if rel not in outputs:
            target = (ROOT / rel).resolve()
            if ROOT in target.parents and target.is_file():
                target.unlink()
                parent = target.parent
                while parent != ROOT and parent.is_dir() and not any(parent.iterdir()):
                    parent.rmdir()
                    parent = parent.parent

    for rel, text in outputs.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    manifest_path.write_text(
        json.dumps({"generated_by": "build.py", "files": sorted(outputs)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )
    nojekyll = ROOT / ".nojekyll"
    if not nojekyll.exists():
        nojekyll.write_text("", encoding="utf-8")

    print("Built %d files:" % len(outputs))
    for rel in sorted(outputs):
        print("  " + rel)

    missing = [p for p in REQUIRED_STATIC if not (ROOT / p).exists()]
    for n in NOTES:
        if not (ROOT / n["og_image"]).exists():
            missing.append(n["og_image"])
    for d in DOWNLOADS:
        if not (ROOT / d["og_image"]).exists():
            missing.append(d["og_image"])
    if missing:
        print("\nMissing static assets (run the font/icon/OG tools first):")
        for p in dict.fromkeys(missing):
            print("  " + p)
        if not args.allow_missing_assets:
            return 1
    else:
        print("\nAll required static assets are present.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
