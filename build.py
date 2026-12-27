#!/usr/bin/env python3
"""Build the EvernightSky static site.

Usage:  python build.py            (also checks that static assets exist)
        python build.py --allow-missing-assets

Sources of truth:
  content/site.json                 name, email, domain, dates
  content/works/<slug>/meta.json    one field log (plus body.html, specimen.html)
  content/notes/<slug>/meta.json    one night note (plus body.html)
  templates/*.html                  page skeletons with {{tokens}}

The generated pages are written next to this file (index.html, work/, notes/,
about/, 404.html ...).  No third-party packages are needed.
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
EMAIL = SITE["email"]
EMAIL_NOTE = SITE["email_note"]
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


WORKS = sorted(load_entries("works"), key=lambda e: (e.get("order", 0), e["slug"]))
NOTES = sorted(load_entries("notes"), key=lambda e: (e.get("order", 0), e["slug"]))
for _seq in (WORKS, NOTES):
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
    ("work", "观测记录", "LOG", href("/#work")),
    ("notes", "夜航手记", "NOTES", href("/#notes")),
    ("about", "关于", "ABOUT", href("/about/")),
)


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
        '  <a class="brand" href="%s/" aria-label="长夜临空 — 回到首页">%s'
        '<span class="brand__name">%s</span>'
        '<span class="brand__latin" lang="en">EVERNIGHTSKY</span></a>\n'
        '  <div class="site-header__right">\n'
        '    <nav class="site-nav" aria-label="主导航">\n      %s\n    </nav>\n'
        '    <button class="theme-toggle" type="button" data-theme-toggle aria-label="切换深浅色主题" title="切换深浅色主题">%s%s</button>\n'
        '  </div>\n'
        '</header>'
        % (BASE, BRAND_MARK, SITE["name"], "\n      ".join(links), MOON_ICON, SUN_ICON)
    )


def footer():
    year = UPDATED[:4]
    return (
        '<footer class="site-footer">\n  <div class="wrap">\n'
        '    <div class="site-footer__top">\n'
        '      <div>\n'
        '        <p class="site-footer__word">长夜临空<span class="site-footer__star" aria-hidden="true">✦</span></p>\n'
        '        <p class="site-footer__en" lang="en">EVERNIGHTSKY — THE NIGHT LOG</p>\n'
        '        <p class="site-footer__tag">一个上海高二学生的观测手记。<br>记录课后的小项目、学校社团，和还在想的问题。</p>\n'
        '      </div>\n'
        '      <div>\n'
        '        <p class="site-footer__label">INDEX / 目录</p>\n'
        '        <nav class="site-footer__nav" aria-label="页脚导航">'
        '<a href="%s/#work">观测记录</a><a href="%s/#notes">夜航手记</a><a href="%s/about/">关于我</a>'
        '<a href="%s/feed.xml">RSS 订阅</a></nav>\n'
        '      </div>\n'
        '      <div>\n'
        '        <p class="site-footer__label">CONTACT / 写信</p>\n'
        '        <a class="site-footer__mail" href="mailto:%s">%s</a>\n'
        '        <p class="site-footer__note">%s</p>\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="site-footer__bottom">\n'
        '      <p>© %s 长夜临空 · EvernightSky</p>\n'
        '      <p><span>纯静态手写页面，没有跟踪脚本。</span> <a href="#main">回到顶部 ↑</a></p>\n'
        '    </div>\n'
        '  </div>\n'
        '</footer>'
        % (BASE, BASE, BASE, BASE, esc(EMAIL), esc(EMAIL), esc(EMAIL_NOTE), year)
    )


def base_context(active):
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
        "description": "长夜临空（EvernightSky），上海的高二学生。这里记录课后的小项目、学校社团，和还没想明白的问题。",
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
# Hand-built SVG: star chart and three poster plates
# --------------------------------------------------------------------------

def sparkle_d(cx, cy, r):
    k = r * 0.16
    return ("M%.2f %.2f Q%.2f %.2f %.2f %.2f Q%.2f %.2f %.2f %.2f "
            "Q%.2f %.2f %.2f %.2f Q%.2f %.2f %.2f %.2f Z") % (
        cx, cy - r, cx + k, cy - k, cx + r, cy,
        cx + k, cy + k, cx, cy + r,
        cx - k, cy + k, cx - r, cy,
        cx - k, cy - k, cx, cy - r)


def chart_svg(works, base):
    """The hero star map. Three numbered, keyboard-focusable stars link to the log."""
    pts = [(163, 304), (250, 166), (332, 286)]
    label_pos = [("start", 181, 311), ("start", 268, 172), ("middle", 332, 322)]
    ticks = []
    for i in range(72):
        ang = math.radians(i * 5 - 90)
        major = i % 6 == 0
        r_in = 192 if major else (200 if i % 3 == 0 else 204)
        x1, y1 = 250 + 214 * math.cos(ang), 250 + 214 * math.sin(ang)
        x2, y2 = 250 + r_in * math.cos(ang), 250 + r_in * math.sin(ang)
        cls = "chart__tick chart__tick--major" if major else "chart__tick"
        ticks.append('<line class="%s" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (cls, x1, y1, x2, y2))

    scatter_pts = [(94, 120), (128, 72), (170, 78), (310, 90), (360, 104), (398, 142),
                   (418, 214), (410, 300), (372, 352), (300, 398), (230, 410), (168, 396),
                   (110, 356), (76, 300), (72, 226), (118, 200), (194, 120), (292, 220),
                   (312, 348), (214, 344), (176, 238), (364, 250)]
    scatter = "\n".join('<circle class="chart__spark--dim" cx="%d" cy="%d" r="%.1f"/>' % (x, y, 1.15 if i % 3 else 1.6)
                        for i, (x, y) in enumerate(scatter_pts))

    links = []
    for i, work in enumerate(works[:3]):
        cx, cy = pts[i]
        anchor, lx, ly = label_pos[i]
        aria = "%s · %s：%s，%s" % (work.get("number", ""), work.get("title", ""), work.get("subtitle", ""), work.get("status", ""))
        links.append(
            '<a class="chart__star" href="%s/work/%s/" aria-label="%s">'
            '<circle class="chart__star-hit" cx="%d" cy="%d" r="34"/>'
            '<circle class="chart__star-focus" cx="%d" cy="%d" r="21"/>'
            '<circle class="chart__star-halo" cx="%d" cy="%d" r="15"/>'
            '<path class="chart__star-core" d="%s"/>'
            '<text class="chart__star-label" x="%d" y="%d" text-anchor="%s">%s %s</text>'
            '</a>'
            % (base, work["slug"], esc(aria), cx, cy, cx, cy, cx, cy, sparkle_d(cx, cy, 7),
               lx, ly, anchor, esc(work.get("number", "")), esc(work.get("title", "")))
        )

    constellation = "M163 304 250 166 332 286"
    svg = (
        '<nav class="chart" aria-label="星图导航：观测记录">\n'
        '  <svg class="chart__svg" viewBox="0 0 500 500" role="group" aria-label="夜航星图：三颗编号星分别通向三条观测记录。">\n'
        '    <title>夜航星图：三条观测记录</title>\n'
        '    <text x="22" y="22" class="chart__coord">31.23°N · 121.47°E</text>\n'
        '    <text x="478" y="22" text-anchor="end" class="chart__coord">SHEET 001 · 3 STARS</text>\n'
        '    <g class="chart__rotor" aria-hidden="true">\n'
        '      <circle class="chart__ring" cx="250" cy="250" r="214"/>\n'
        '      <circle class="chart__ring chart__ring--dashed" cx="250" cy="250" r="186"/>\n'
        '      <circle class="chart__ring chart__ring--inner" cx="250" cy="250" r="126"/>\n'
        '      <g>%s</g>\n'
        '      <path class="chart__cardinal-tick" d="M250 24v24M476 250h-24M250 476v-24M24 250h24"/>\n'
        '    </g>\n'
        '    <g aria-hidden="true">\n'
        '      <line class="chart__axis" x1="250" y1="48" x2="250" y2="452"/>\n'
        '      <line class="chart__axis" x1="48" y1="250" x2="452" y2="250"/>\n'
        '      <circle class="chart__center" cx="250" cy="250" r="2.6"/>\n'
        '      <circle class="chart__center" cx="250" cy="250" r="13" fill="none"/>\n'
        '      %s\n'
        '      <path class="chart__constellation" d="%s"/>\n'
        '      <path class="chart__ext" d="M332 286 392 206"/>\n'
        '      <circle class="chart__spark chart__spark--dim" cx="392" cy="206" r="3"/>\n'
        '      <text x="402" y="211" class="chart__coord">NEXT</text>\n'
        '    </g>\n'
        '    %s\n'
        '  </svg>\n'
        '  <p class="chart__cap"><span>FIG. 01 — NIGHT CHART</span><span class="chart__cap-label">点一颗编号星，读一条记录 ↘</span></p>\n'
        '</nav>'
    ) % ("\n      ".join(ticks), scatter, constellation, "\n    ".join(links))
    return svg


def plate_svg(kind):
    """Small original drawings for the three list rows (16:9)."""
    if kind == "board":
        rows = []
        for i, y in enumerate((96, 116, 136)):
            rows.append(
                '<rect x="34" y="%d" width="119" height="16" rx="1" class="plate__paper--dim"/>'
                '<circle cx="42" cy="%d" r="1.8" class="plate__accent"/>'
                '<line x1="50" y1="%d" x2="%d" y2="%d" class="plate__dimline"/>'
                % (y, y + 8, y + 8, (112 - i * 16), y + 8)
            )
        return (
            '<svg viewBox="0 0 320 180" role="presentation" focusable="false" aria-hidden="true">\n'
            '  <rect x="20" y="22" width="148" height="136" rx="2" class="plate__paper"/>\n'
            '  <line x1="34" y1="38" x2="88" y2="38" class="plate__accentline"/>\n'
            '  <text x="34" y="68" class="plate__big" style="font-family:var(--font-serif);font-size:32px;letter-spacing:.06em">拾光</text>\n'
            '  <text x="34" y="84" class="plate__small">LOST &amp; FOUND</text>\n'
            '  %s\n'
            '  <text x="34" y="164" class="plate__small">03 / CAMPUS</text>\n'
            '  <g transform="rotate(7 232 88)">\n'
            '    <rect x="176" y="48" width="118" height="78" rx="2" class="plate__paper"/>\n'
            '    <text x="190" y="68" class="plate__small" style="fill:var(--accent)">FOUND</text>\n'
            '    <line x1="190" y1="79" x2="270" y2="79" class="plate__dimline"/>\n'
            '    <line x1="190" y1="89" x2="248" y2="89" class="plate__dimline"/>\n'
            '    <line x1="190" y1="101" x2="224" y2="101" class="plate__accentline"/>\n'
            '  </g>\n'
            '  <circle cx="216" cy="118" r="27" class="plate__ring"/>\n'
            '  <path d="M216 104c1 7 4 10 11 11-7 1-10 4-11 11-1-7-4-10-11-11 7-1 10-4 11-11Z" class="plate__accent"/>\n'
            '  <line x1="237" y1="137" x2="254" y2="155" class="plate__ring plate__ring--accent"/>\n'
            '  <path d="M292 26l2.3 7.7 7.7 2.3-7.7 2.3-2.3 7.7-2.3-7.7-7.7-2.3 7.7-2.3z" class="plate__accent"/>\n'
            '  <circle cx="60" cy="168" r="1.5" class="plate__dust"/>\n'
            '</svg>'
        ) % "\n  ".join(rows)

    if kind == "wave":
        return (
            '<svg viewBox="0 0 320 180" role="presentation" focusable="false" aria-hidden="true">\n'
            '  <rect x="22" y="16" width="276" height="148" rx="2" class="plate__paper"/>\n'
            '  <text x="38" y="40" class="plate__small" style="fill:var(--accent)">WANFENG FILM CLUB</text>\n'
            '  <text x="38" y="78" class="plate__big" style="font-family:var(--font-serif);font-size:32px;letter-spacing:.08em">晚风放映</text>\n'
            '  <text x="38" y="96" class="plate__small">FRIDAY · 18:30 · ROOM 2F</text>\n'
            '  <circle cx="248" cy="66" r="39" class="plate__ring plate__ring--accent"/>\n'
            '  <circle cx="248" cy="66" r="30" class="plate__ring"/>\n'
            '  <path d="M248 36c1 12 7 18 19 21-12 3-18 9-19 21-1-12-7-18-19-21 12-3 18-9 19-21Z" class="plate__accent"/>\n'
            '  <path d="M50 120q12-8 24 0t24 0 24 0 24 0 24 0 24 0 24 0 24 0 24 0" class="plate__line"/>\n'
            '  <path d="M50 134q12-8 24 0t24 0 24 0 24 0 24 0 24 0 24 0 24 0 24 0" class="plate__line" opacity=".65"/>\n'
            '  <path d="M50 148q12-8 24 0t24 0 24 0 24 0 24 0 24 0 24 0 24 0 24 0" class="plate__dimline"/>\n'
            '  <circle cx="292" cy="42" r="1.5" class="plate__dust"/>\n'
            '  <circle cx="54" cy="24" r="1.2" class="plate__dust"/>\n'
            '</svg>'
        )

    # orbit — the 25-minute timer
    return (
        '<svg viewBox="0 0 320 180" role="presentation" focusable="false" aria-hidden="true">\n'
        '  <text x="22" y="30" class="plate__small">ONE THING / 25 MIN</text>\n'
        '  <text x="22" y="66" class="plate__big" style="font-family:var(--font-serif);font-size:30px;letter-spacing:.08em">一小时</text>\n'
        '  <ellipse cx="220" cy="98" rx="122" ry="37" transform="rotate(-20 220 98)" class="plate__ring"/>\n'
        '  <ellipse cx="220" cy="98" rx="89" ry="23" transform="rotate(27 220 98)" class="plate__ring" stroke-dasharray="2 5"/>\n'
        '  <circle cx="220" cy="98" r="50" class="plate__ring"/>\n'
        '  <path d="M220 48A50 50 0 0 1 267.0 114.3" class="plate__ring plate__ring--accent"/>\n'
        '  <text x="220" y="110" text-anchor="middle" class="plate__big" style="font-size:43px">25</text>\n'
        '  <text x="220" y="128" text-anchor="middle" class="plate__small">MINUTES</text>\n'
        '  <circle cx="220" cy="48" r="4" class="plate__accent"/>\n'
        '  <circle cx="97" cy="138" r="3" class="plate__accent"/>\n'
        '  <circle cx="304" cy="126" r="2" class="plate__spark--dim"/>\n'
        '  <path d="M30 158h260" class="plate__dimline"/>\n'
        '  <text x="30" y="172" class="plate__small">START · PAUSE · RESET</text>\n'
        '</svg>'
    )


# --------------------------------------------------------------------------
# Home page pieces
# --------------------------------------------------------------------------

def sample_tag(entry, label, css="tag tag--sample"):
    """Small inline marker for sample content; disappears for real entries."""
    if not entry.get("sample"):
        return ""
    if not css:
        return '<span>%s</span>' % label
    return '<span class="%s">%s</span>' % (css, label)


def sample_banner(entry, label):
    """Full-width notice shown above sample entries; omitted once sample is false."""
    if not entry.get("sample"):
        return ""
    return ('<div class="wrap"><aside class="sample-banner" role="note" aria-label="关于示例内容">'
            '<span class="sample-banner__k">%s</span><p>%s</p></aside></div>'
            % (label, esc(entry.get("sample_note", ""))))


def work_rows(works, base):
    rows = []
    for w in works:
        rows.append(
            '<li class="record" id="%s">\n'
            '  <a class="record__link" href="%s/work/%s/" aria-labelledby="rec-title-%s">\n'
            '    <span class="record__idx" aria-hidden="true">%s</span>\n'
            '    <div class="record__main">\n'
            '      <p class="record__kicker"><span>%s</span>%s</p>\n'
            '      <h3 class="record__title" id="rec-title-%s">%s<span class="record__sub">%s</span></h3>\n'
            '      <p class="record__desc">%s</p>\n'
            '      <p class="record__meta">%s</p>\n'
            '    </div>\n'
            '    <span class="record__plate" aria-hidden="true">%s</span>\n'
            '    <span class="record__arrow" aria-hidden="true">↗</span>\n'
            '  </a>\n'
            '</li>'
            % (esc(w["slug"]), base, w["slug"], esc(w["slug"]), esc(w.get("number", "")),
               esc(w.get("kicker", "")), sample_tag(w, "示例"), esc(w["slug"]), esc(w["title"]), esc(w.get("subtitle", "")),
               esc(w.get("card_desc", "")), esc(w.get("card_meta", "")), plate_svg(w.get("plate", "orbit")))
        )
    return "\n".join(rows)


def note_cards(notes, base):
    cards = []
    for n in notes:
        cards.append(
            '<article class="note-card">\n'
            '  <p class="note-card__meta"><span class="note-card__no">%s</span><span>%s</span>'
            '<span class="sep" aria-hidden="true">/</span><time datetime="%s">%s</time>'
            '<span class="sep" aria-hidden="true">/</span><span>%s</span></p>\n'
            '  <h3 class="note-card__title"><a class="note-card__link" href="%s/notes/%s/">%s</a></h3>\n'
            '  <p class="note-card__deck">%s</p>\n'
            '  <p class="note-card__foot"><span>文 / 长夜临空</span>%s'
            '<span class="note-card__more">读这篇 <i aria-hidden="true">↗</i></span></p>\n'
            '</article>'
            % (esc(n.get("number", "")), esc(n.get("category", "")), esc(n["date_iso"]), esc(n["date"]),
               esc(n.get("reading", "")), base, n["slug"], esc(n["title"]), esc(n.get("excerpt", "")),
               sample_tag(n, "示例手记", ""))
        )
    return "\n".join(cards)


# --------------------------------------------------------------------------
# Entry pages: table of contents, pager
# --------------------------------------------------------------------------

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
    # The label logic calls this collection "works", but its URL folder is "work".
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
    # With a single link, CSS grid places the "next" link in the right column.
    return "\n    ".join(parts)


# --------------------------------------------------------------------------
# Page builders
# --------------------------------------------------------------------------

def build_home():
    head = head_extra(
        og_title="长夜临空 EvernightSky — 夜航观测手记",
        og_description="上海高二在读。这里记录课后的小项目、学校社团，还有一些还没想明白的问题。",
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
    ctx = {
        "chart": chart_svg(WORKS, BASE),
        "work_rows": work_rows(WORKS, BASE),
        "note_cards": note_cards(NOTES, BASE),
        "work_count": len(WORKS),
        "note_count": len(NOTES),
    }
    return full_page(
        "home", ctx, None,
        "长夜临空 EvernightSky｜夜航观测手记",
        SITE["description"],
        head,
    )


def build_work_pages():
    pages = {}
    for i, w in enumerate(WORKS):
        page_url = abs_url("/work/%s/" % w["slug"])
        head = head_extra(
            og_title="%s · %s" % (w["title"], w.get("subtitle", "")),
            og_description=w.get("seo_description", w.get("deck", "")),
            og_image=w["og_image"],
            og_image_alt="%s「%s」的分享图：深墨蓝夜色上的标题与简介，右侧是一张原创界面草图（不是截图）。" % (w["title"], w.get("subtitle", "")),
            canonical=page_url,
            og_type="article",
            jsonld=[
                {
                    "@context": "https://schema.org",
                    "@type": "CreativeWork",
                    "@id": page_url + "#entry",
                    "name": "%s：%s" % (w["title"], w.get("subtitle", "")),
                    "headline": "%s：%s" % (w["title"], w.get("subtitle", "")),
                    "url": page_url,
                    "description": w.get("seo_description", w.get("deck", "")),
                    "inLanguage": "zh-CN",
                    "creator": {"@id": PERSON_ID},
                    "image": abs_url("/" + w["og_image"]),
                    "genre": w.get("kicker", ""),
                    "creativeWorkStatus": w.get("status", ""),
                },
                breadcrumb_ld([("首页", abs_url("/")), ("观测记录", abs_url("/#work")), (w["title"], page_url)]),
            ],
        )
        facts = "\n".join(
            "<div><dt>%s</dt><dd>%s</dd></div>" % (esc(label), esc(value))
            for label, value in w.get("facts", [])
        )
        ctx = {
            "title": w["title"], "number": w.get("number", ""), "kicker": w.get("kicker", ""),
            "subtitle": w.get("subtitle", ""), "deck": w.get("deck", ""), "facts": facts,
            "sample_note": w.get("sample_note", ""), "specimen": w.get("specimen", ""),
            "sample_tag": sample_tag(w, "示例内容"), "sample_banner": sample_banner(w, "示例内容"),
            "visual_caption": w.get("visual_caption", ""), "toc": toc_html(w["body"]),
            "body": w["body"], "pager": pager_html(WORKS, i, "works"),
        }
        pages["work/%s/index.html" % w["slug"]] = full_page(
            "work", ctx, "work", w.get("seo_title", w["title"]),
            w.get("seo_description", w.get("deck", "")), head,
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
            "date": n["date"], "reading": n.get("reading", ""), "sample_note": n.get("sample_note", ""),
            "sample_tag": sample_tag(n, "示例手记"), "sample_banner": sample_banner(n, "示例手记"),
            "toc": toc_html(n["body"]), "body": n["body"], "pager": pager_html(ordered, i, "notes"),
        }
        pages["notes/%s/index.html" % n["slug"]] = full_page(
            "note", ctx, "notes", n.get("seo_title", n["title"]),
            n.get("seo_description", n.get("deck", "")), head,
        )
    return pages


def build_about():
    head = head_extra(
        og_title="关于我，和这个站 — 长夜临空 EvernightSky",
        og_description="长夜临空（EvernightSky），上海的高二学生。这个站为什么叫夜航观测手记，以及怎么写信给我。",
        og_image="assets/og/about.jpg",
        og_image_alt="「关于我，和这个站」的分享图：暖纸色底上的标题，右侧是一枚带刻度的罗盘星图，下方写着坐标 31.23°N / 121.47°E · SHANGHAI。",
        canonical=abs_url("/about/"),
        jsonld=[
            {"@context": "https://schema.org", "@graph": [person_ld(include_address=True)]},
            breadcrumb_ld([("首页", abs_url("/")), ("关于我", abs_url("/about/"))]),
        ],
    )
    ctx = {
        "updated": UPDATED, "updated_display": UPDATED_DISPLAY,
        "email": EMAIL, "email_note": EMAIL_NOTE,
    }
    return full_page(
        "about", ctx, "about",
        "关于我和这个站｜长夜临空 EvernightSky",
        "长夜临空（EvernightSky），上海的高二学生。这里说说我是谁、为什么叫这个名字，以及这个站会有什么。",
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
    urls += [abs_url("/work/%s/" % w["slug"]) for w in WORKS]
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
        '    <description>关于网页、排版，还有社团里学到的那些小事。</description>\n'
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
    "assets/css/site.css", "assets/js/site.js", "assets/images/grain.png",
    "assets/fonts/noto-serif-sc-600.woff2", "assets/fonts/noto-sans-sc-400.woff2",
    "assets/fonts/noto-sans-sc-600.woff2", "assets/fonts/cormorant-garamond-italic-500.woff2",
    "assets/fonts/ibm-plex-mono-400.woff2", "assets/fonts/ibm-plex-mono-500.woff2",
    "assets/icons/favicon.svg", "assets/icons/favicon-32.png", "assets/icons/apple-touch-icon.png",
    "assets/icons/icon-192.png", "assets/icons/icon-512.png",
    "assets/og/home.jpg", "assets/og/about.jpg",
]


def main():
    parser = argparse.ArgumentParser(description="Build the EvernightSky static site")
    parser.add_argument("--allow-missing-assets", action="store_true",
                        help="write HTML even when fonts/icons/OG images have not been generated yet")
    args = parser.parse_args()

    outputs = {}
    outputs["index.html"] = build_home()
    outputs.update(build_work_pages())
    outputs.update(build_note_pages())
    outputs["about/index.html"] = build_about()
    outputs["404.html"] = build_404()
    outputs["sitemap.xml"] = build_sitemap()
    outputs["feed.xml"] = build_feed()
    outputs["robots.txt"] = build_robots()
    outputs["site.webmanifest"] = build_manifest()

    # Fail the build rather than shipping raw template tokens to visitors.
    unresolved = [rel for rel, text in outputs.items()
                  if rel.endswith((".html", ".xml")) and TOKEN_RE.search(text)]
    if unresolved:
        print("Unresolved template tokens in: " + ", ".join(unresolved), file=sys.stderr)
        return 1

    # Remove pages produced by a previous build that no longer exist (renamed slugs etc.).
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
    # Keep GitHub Pages from running Jekyll (harmless elsewhere).
    nojekyll = ROOT / ".nojekyll"
    if not nojekyll.exists():
        nojekyll.write_text("", encoding="utf-8")

    print("Built %d files:" % len(outputs))
    for rel in sorted(outputs):
        print("  " + rel)

    missing = [p for p in REQUIRED_STATIC if not (ROOT / p).exists()]
    for w in WORKS:
        if not (ROOT / w["og_image"]).exists():
            missing.append(w["og_image"])
    for n in NOTES:
        if not (ROOT / n["og_image"]).exists():
            missing.append(n["og_image"])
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
