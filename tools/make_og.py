#!/usr/bin/env python3
"""Render the 1200×630 Open Graph cards with the real site fonts.

    python tools/make_og.py             # all cards
    python tools/make_og.py home about  # a subset

Each card is a small hand-built HTML/CSS composition (same palette, type and
star-chart vocabulary as the site), screenshotted with Playwright's Chromium
(here: the installed Microsoft Edge) and saved as progressive JPEG.
Requires:  pip install playwright pillow
"""
from __future__ import annotations

import argparse
import html
import random
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402  (reads content/ and exposes the shared charts)

OUT = ROOT / "assets" / "og"
RAW = ROOT / ".cache" / "og-raw"

OG_CSS = r"""
html.og-html { width:1200px; height:630px; overflow:hidden; scroll-behavior:auto; }
html.og-html body.og-body { width:1200px; height:630px; min-height:0; margin:0; overflow:hidden;
  font-size:24px; line-height:1.6; }
.og-html *, .og-html *::before, .og-html *::after { animation:none !important; transition:none !important; }
.og-card { position:relative; width:1200px; height:630px; overflow:hidden; isolation:isolate; }
.og-bg { position:absolute; inset:0; z-index:-2;
  background: radial-gradient(44% 72% at 87% 24%,rgba(242,130,88,.17),transparent 70%),
              radial-gradient(46% 62% at 18% 100%,rgba(104,140,176,.11),transparent 70%),
              linear-gradient(135deg,#070B15 0%,#080E1A 52%,#0D1626 100%); }
.og-html[data-theme="light"] .og-bg {
  background: radial-gradient(44% 72% at 87% 24%,rgba(166,63,30,.12),transparent 70%),
              radial-gradient(46% 62% at 18% 100%,rgba(92,130,166,.10),transparent 70%),
              linear-gradient(135deg,#F2ECDF 0%,#EFE7D7 52%,#E7DCC8 100%); }
.og-stars { position:absolute; inset:0; z-index:-1; }
.og-star { position:absolute; border-radius:50%; background:var(--ink); }
.og-frame { position:absolute; inset:23px; border:1px solid var(--line); pointer-events:none; }
.og-top { position:absolute; left:64px; right:64px; top:44px; height:32px; display:flex;
  justify-content:space-between; align-items:center; z-index:5; font-family:var(--font-mono);
  font-size:15px; line-height:1; letter-spacing:.13em; color:var(--ink-3); white-space:nowrap; }
.og-brand { display:flex; align-items:center; gap:12px; color:var(--ink); }
.og-brand svg { width:30px; height:30px; flex:none; color:var(--accent); }
.og-brand__name { font-family:var(--font-serif); font-weight:600; font-size:18px; letter-spacing:.14em; }
.og-brand__latin { font-family:var(--font-mono); font-size:12px; letter-spacing:.16em; color:var(--ink-3); padding-top:2px; }
.og-top__right { display:flex; align-items:center; gap:16px; }
.og-top__label { letter-spacing:.14em; text-transform:uppercase; }
.og-foot { position:absolute; left:64px; right:64px; bottom:34px; display:flex;
  justify-content:space-between; align-items:baseline; gap:20px; padding-top:15px;
  border-top:1px solid var(--line); font-family:var(--font-mono); font-size:14px; line-height:1.6;
  letter-spacing:.08em; color:var(--ink-3); z-index:6; white-space:nowrap; }
.og-kicker { font-family:var(--font-mono); font-size:17px; line-height:1.6; letter-spacing:.08em;
  color:var(--ink-3); display:flex; align-items:center; flex-wrap:wrap; gap:10px; }
.og-kicker__accent { color:var(--accent); }
.og-kicker__rule { display:inline-block; width:26px; height:1px; background:var(--line-strong); }

/* home */
.og-home__text { position:absolute; left:64px; top:112px; width:640px; }
.og-home__title { margin-top:12px; font-family:var(--font-serif); font-weight:600; font-size:152px;
  line-height:1.08; letter-spacing:.04em; color:var(--ink); white-space:nowrap; }
.og-home__latin { margin-top:-3px; font-family:var(--font-display); font-style:italic; font-weight:500;
  font-size:106px; line-height:.96; letter-spacing:.005em; color:var(--accent); white-space:nowrap; }
.og-home__line { margin-top:24px; font-size:28px; line-height:1.5; letter-spacing:.03em; color:var(--ink-2); white-space:nowrap; }
.og-home__chart { position:absolute; right:36px; top:94px; width:440px; z-index:1; }
.og-home__chart .chart { width:440px; max-width:440px; margin:0; align-self:auto; justify-self:auto; }
.og-home__chart .chart__cap { display:none; }

/* about (daylight card) */
.og-about__text { position:absolute; left:64px; top:112px; width:640px; }
.og-about__title { margin-top:14px; font-family:var(--font-serif); font-weight:600; letter-spacing:.04em; color:var(--ink); }
.og-about__title span { display:block; }
.og-about__t1 { font-size:118px; line-height:1.04; white-space:nowrap; }
.og-about__t2 { margin-top:4px; font-size:86px; line-height:1.26; white-space:nowrap; }
.og-about__lead { margin-top:20px; font-size:27px; line-height:1.65; letter-spacing:.02em; color:var(--ink-2); }
.og-about__compass { position:absolute; right:60px; top:112px; width:392px; }
.og-about__compass svg { width:100%; height:auto; display:block; }

/* field logs */
.og-work__text { position:absolute; left:64px; top:112px; width:630px; }
.og-work__title { margin-top:10px; font-family:var(--font-serif); font-weight:600; line-height:1.12;
  letter-spacing:.035em; color:var(--ink); white-space:nowrap; }
.og-work__sub { margin-top:7px; font-size:35px; line-height:1.4; letter-spacing:.02em; color:var(--ink-2); }
.og-work__desc { margin-top:20px; max-width:560px; font-size:26px; line-height:1.72; letter-spacing:.01em; color:var(--ink-2); }
.og-work__art { position:absolute; right:52px; top:158px; width:432px; z-index:2; }
.og-work__plate { border:1px solid var(--line-strong); border-radius:4px; overflow:hidden;
  background:var(--surface); box-shadow:0 32px 70px rgba(0,0,0,.38); transform:rotate(-2.5deg);
  transform-origin:50% 50%; }
.og-work__plate svg { display:block; width:100%; height:auto; }
.og-work__cap { margin-top:22px; font-family:var(--font-mono); font-size:14px; line-height:1.6;
  letter-spacing:.06em; color:var(--ink-3); text-align:right; white-space:nowrap; }
.og-work__ring { position:absolute; right:22px; top:118px; width:490px; height:490px;
  border:1px solid var(--line); border-radius:50%; z-index:0; }
.og-work__orbit { position:absolute; right:24px; top:118px; width:490px; height:490px; z-index:0; }

/* downloads — a field kit, not a screenshot */
.og-kit__text { position:absolute; left:64px; top:102px; width:700px; }
.og-kit__title { margin-top:14px; font-family:var(--font-serif); font-weight:600; letter-spacing:.04em; color:var(--ink); }
.og-kit__title span { display:block; font-size:104px; line-height:1.06; white-space:nowrap; }
.og-kit__title .og-kit__title-b { margin-top:2px; font-size:128px; line-height:1; letter-spacing:.02em; color:var(--accent); }
.og-kit__sub { margin-top:14px; font-size:29px; line-height:1.5; letter-spacing:.02em; color:var(--ink-2); white-space:nowrap; }
.og-kit__desc { margin-top:8px; font-size:24px; line-height:1.7; letter-spacing:.015em; color:var(--ink-2); white-space:nowrap; }
.og-kit__ring { position:absolute; right:26px; top:120px; width:506px; height:506px; border:1px solid var(--line); border-radius:50%; z-index:0; }
.og-kit__ring::after { content:""; position:absolute; inset:26px; border:1px dashed var(--line); border-radius:50%; }
.og-kit__art { position:absolute; right:48px; top:184px; width:468px; z-index:2; }
.og-kit__plate { border:1px solid var(--line-strong); border-radius:4px; overflow:hidden;
  background:var(--surface); box-shadow:0 32px 70px rgba(0,0,0,.42); transform:rotate(-2.2deg); }
.og-kit__plate svg { display:block; width:100%; height:auto; }
.og-kit__cap { margin-top:26px; font-family:var(--font-mono); font-size:14px; line-height:1.6;
  letter-spacing:.045em; color:var(--ink-3); text-align:right; white-space:nowrap; }
.og-kit__meta { margin-top:16px; display:flex; gap:10px; justify-content:flex-end; }
.og-kit__meta span { padding:6px 12px 5px; border:1px solid var(--line-strong); border-radius:2px;
  font-family:var(--font-mono); font-size:14px; line-height:1.6; letter-spacing:.06em; color:var(--ink-2); }

/* night notes */
.og-note__text { position:absolute; left:64px; top:112px; width:760px; }
.og-note__title { margin-top:14px; font-family:var(--font-serif); font-weight:600; font-size:86px;
  line-height:1.34; letter-spacing:.02em; color:var(--ink); white-space:nowrap; }
.og-note__excerpt { margin-top:24px; max-width:740px; font-size:26px; line-height:1.78; letter-spacing:.01em; color:var(--ink-2); }
.og-note__seal { position:absolute; right:54px; top:160px; width:304px; transform:rotate(-5deg); z-index:1; }
.og-note__seal svg { display:block; width:100%; height:auto; overflow:visible; }
.og-seal__ticks line { stroke:var(--ink-3); stroke-width:1; opacity:.5; }
.og-seal__cap { font-family:var(--font-mono); font-size:12px; letter-spacing:.16em; fill:var(--ink-3); }
.og-seal__num { font-family:var(--font-display); font-style:italic; font-weight:500; font-size:96px;
  letter-spacing:.01em; fill:var(--accent); }
"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401
        pass

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def star_spans(seed, count, avoid):
    rng = random.Random(seed)
    out = []
    tries = 0
    while len(out) < count and tries < count * 20:
        tries += 1
        x = rng.uniform(2.5, 97.5)
        y = rng.uniform(2.5, 96)
        if avoid and avoid[0] <= x <= avoid[2] and avoid[1] <= y <= avoid[3]:
            continue
        size = rng.choice([1.1, 1.3, 1.5, 1.8, 2.1, 2.5])
        opacity = rng.choice([.18, .24, .3, .38, .48, .6])
        out.append('<i class="og-star" style="left:%.2f%%;top:%.2f%%;width:%.1fpx;height:%.1fpx;opacity:%.2f"></i>'
                   % (x, y, size, size, opacity))
    return '<div class="og-stars" aria-hidden="true">%s</div>' % "".join(out)


def brand():
    return ('<div class="og-brand">%s<span class="og-brand__name">长夜临空</span>'
            '<span class="og-brand__latin">EVERNIGHTSKY</span></div>' % build.BRAND_MARK)


def topbar(label):
    return '<div class="og-top">%s<div class="og-top__right"><span class="og-top__label">%s</span></div></div>' % (
        brand(), html.escape(label))

def footer():
    return ('<div class="og-foot"><span>长夜临空 · EvernightSky</span>'
            '<span>上海 · 31.23°N / 121.47°E</span>'
            '<span>夜航观测手记 · THE NIGHT LOG</span></div>')


def card_open(data_theme=None, extra_class=""):
    return '<div class="og-card %s">' % extra_class


def page_html(body, light=False):
    root_attr = ' data-theme="light"' if light else ""
    return ('<!doctype html><html lang="zh-CN"%s class="og-html"><head><meta charset="utf-8">'
            '<link rel="stylesheet" href="assets/css/site.css"><link rel="stylesheet" href="assets/css/nightlog.css"><style>%s</style></head>'
            '<body class="og-body">%s</body></html>' % (root_attr, OG_CSS, body))


# --------------------------------------------------------------------------
# individual cards
# --------------------------------------------------------------------------

def home_html():
    body = (
        card_open(extra_class="og-home-card")
        + '<div class="og-bg"></div>' + star_spans(101, 70, (4, 14, 60, 84))
        + '<div class="og-frame"></div>'
        + topbar("PERSONAL FIELD LOG — 2026")
        + '<div class="og-home__text" data-fit>'
          '<p class="og-kicker"><span class="og-kicker__accent">FIELD LOG — 001</span>'
          '<span class="og-kicker__rule"></span><span>上海 · 高二在读</span></p>'
          '<h1 class="og-home__title">长夜临空</h1>'
          '<p class="og-home__latin">EvernightSky</p>'
          '<p class="og-home__line">上海高二在读。写夜航手记，也做一点小工具。</p>'
          '</div>'
        + '<div class="og-home__chart" data-fit>%s</div>' % build.chart_svg("")
        + footer() + '</div>'
    )
    return page_html(body)


def compass_svg():
    cx = cy = 210.0
    import math
    ticks = []
    for i in range(72):
        ang = math.radians(i * 5 - 90)
        major = i % 6 == 0
        r1 = 191
        r2 = 179 if major else 185
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        x2, y2 = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)
        ticks.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="var(--%s)" stroke-width="1" opacity="%s"/>'
                     % (x1, y1, x2, y2, "ink-2" if major else "ink-3", ".7" if major else ".42"))
    return (
        '<svg viewBox="0 0 420 440" role="img" aria-label="关于本站：一张罗盘星图">'
        '<circle cx="210" cy="210" r="191" fill="none" stroke="var(--line-strong)" stroke-width="1"/>'
        '<circle cx="210" cy="210" r="163" fill="none" stroke="var(--line)" stroke-dasharray="1 7"/>'
        '<circle cx="210" cy="210" r="124" fill="none" stroke="var(--line)"/>'
        '<g>%s</g>'
        '<line x1="210" y1="86" x2="210" y2="334" stroke="var(--line)" stroke-dasharray="2 6"/>'
        '<line x1="86" y1="210" x2="334" y2="210" stroke="var(--line)" stroke-dasharray="2 6"/>'
        '<text x="210" y="79" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="14" letter-spacing="2" fill="var(--ink-2)">N</text>'
        '<text x="349" y="215" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="14" fill="var(--ink-2)">E</text>'
        '<text x="210" y="351" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="14" fill="var(--ink-2)">S</text>'
        '<text x="71" y="215" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="14" fill="var(--ink-2)">W</text>'
        '<path d="%s" fill="var(--accent)"/>'
        '<path d="%s" fill="var(--ink)"/>'
        '<circle cx="210" cy="210" r="5" fill="var(--bg)"/>'
        '<text x="210" y="429" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="13" letter-spacing="2" fill="var(--ink-3)">31.23°N / 121.47°E · SHANGHAI</text>'
        '</svg>'
    ) % ("".join(ticks), build.sparkle_d(210, 210, 64), build.sparkle_d(292, 126, 13))


def about_html():
    body = (
        card_open(extra_class="og-about-card") + '<div class="og-bg"></div>'
        + '<div class="og-frame"></div>'
        + topbar("ABOUT THIS SITE — SHANGHAI")
        + '<div class="og-about__text" data-fit>'
          '<p class="og-kicker"><span class="og-kicker__accent">ABOUT — 长夜临空</span>'
          '<span class="og-kicker__rule"></span><span>上海 · 高二在读</span></p>'
          '<h1 class="og-about__title"><span class="og-about__t1">关于这个站</span>'
          '<span class="og-about__t2">不写自传</span></h1>'
          '<p class="og-about__lead">这里说明它是什么、<br>现在放了什么、怎样联系。</p>'
          '</div>'
        + '<div class="og-about__compass" data-fit>%s</div>' % compass_svg()
        + footer() + '</div>'
    )
    return page_html(body, light=True)


def work_html(w):
    n = len(w["title"])
    size = {2: 158, 3: 146, 4: 122}.get(n, 112)
    plate = build.plate_svg(w.get("plate", "orbit"))
    kicker = html.escape(w.get("kicker", "") + " · " + w.get("date_label", ""))
    body = (
        card_open(extra_class="og-work-card") + '<div class="og-bg"></div>'
        + star_spans(200 + w.get("order", 0), 55, (2, 14, 68, 92))
        + '<div class="og-frame"></div>'
        + topbar(w.get("og_label", "FIELD LOG"))
        + '<div class="og-work__text" data-fit>'
        + '<p class="og-kicker"><span>' + kicker
        + '</span><span class="og-kicker__rule"></span><span>' + html.escape(w.get("status", "")) + '</span></p>'
        + '<h1 class="og-work__title" style="font-size:' + str(size) + 'px">' + html.escape(w["title"]) + '</h1>'
        + '<p class="og-work__sub">' + html.escape(w.get("subtitle", "")) + '</p>'
        + '<p class="og-work__desc">' + html.escape(w.get("card_desc", "")) + '</p>'
        + '</div>'
        + '<div class="og-work__art" data-fit>'
        + '<div class="og-work__plate">' + plate + '</div>'
        + '<p class="og-work__cap">图 01 · 界面草图 / 原创绘制，不是截图</p>'
        + '</div>'
        + footer() + '</div>'
    )
    return page_html(body)



def note_html(n, idx):
    body = (
        card_open(extra_class="og-note-card") + '<div class="og-bg"></div>'
        + star_spans(300 + idx, 70, (2, 14, 70, 93))
        + '<div class="og-frame"></div>'
        + topbar(n.get("og_label", "NIGHT NOTE"))
        + '<div class="og-note__text" data-fit>'
        + '<p class="og-kicker"><span class="og-kicker__accent">' + html.escape(n.get("category", "")) + '</span>'
        + '<span class="og-kicker__rule"></span><span>'
        + html.escape(n.get("date", "")) + ' · ' + html.escape(n.get("reading", "")) + '</span></p>'
        + '<h1 class="og-note__title">' + html.escape(n["title"]).replace("，", "，<br>") + '</h1>'
        + '<p class="og-note__excerpt">' + html.escape(n.get("excerpt", "")) + '</p>'
        + '</div>'
        + '<div class="og-note__seal" data-fit>' + seal_svg(n.get("number", "")) + '</div>'
        + footer() + '</div>'
    )
    return page_html(body)


def download_html(d):
    title = d["title"].split()
    first = "".join(title[:-1]) if len(title) > 1 else d["title"]
    second = title[-1] if len(title) > 1 else d.get("subtitle", "")
    body = (
        card_open(extra_class="og-kit-card") + '<div class="og-bg"></div>'
        + star_spans(400 + d.get("order", 0), 66, (2, 14, 64, 93))
        + '<div class="og-frame"></div>'
        + topbar("FIELD KIT — " + d.get("number", "") + " / 双平台下载")
        + '<div class="og-kit__text" data-fit>'
        + '<p class="og-kicker"><span class="og-kicker__accent">FIELD KIT — ' + html.escape(d.get("number", "")) + '</span>'
        + '<span class="og-kicker__rule"></span><span>' + html.escape(d.get("version", "")) + ' / 可下载</span></p>'
        + '<h1 class="og-kit__title"><span>' + html.escape(first) + '</span>'
        + '<span class="og-kit__title-b">' + html.escape(second) + '</span></h1>'
        + '<p class="og-kit__sub">' + html.escape(d.get("subtitle", "")) + ' · Windows x64 &amp; Android</p>'
        + '<p class="og-kit__desc">把 BEST 30 与 NEW 20，排成一张自己的成绩图。</p>'
        + '</div>'
        + '<div class="og-kit__ring" aria-hidden="true"></div>'
        + '<div class="og-kit__art" data-fit>'
        + '<div class="og-kit__plate">' + build.kit_plate_svg() + '</div>'
        + '<p class="og-kit__cap">图 01 · 成绩排版示意 / 原创绘制，不是软件截图</p>'
        + '<div class="og-kit__meta"><span>WINDOWS x64</span><span>ANDROID 7.0+</span></div>'
        + '</div>'
        + footer() + '</div>'
    )
    return page_html(body)


def seal_svg(number):
    import math
    ticks = []
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        major = i % 5 == 0
        r1, r2 = 154, (144 if major else 149)
        x1, y1 = 160 + r1 * math.cos(ang), 160 + r1 * math.sin(ang)
        x2, y2 = 160 + r2 * math.cos(ang), 160 + r2 * math.sin(ang)
        ticks.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"/>' % (x1, y1, x2, y2, "1.2" if major else "0.9"))
    return (
        '<svg viewBox="0 0 320 320" aria-hidden="true">'
        '<circle cx="160" cy="160" r="156" fill="none" stroke="var(--line-strong)" stroke-width="1"/>'
        '<circle cx="160" cy="160" r="135" fill="none" stroke="var(--line)" stroke-dasharray="1 6"/>'
        '<g class="og-seal__ticks">%s</g>'
        '<text x="160" y="83" text-anchor="middle" class="og-seal__cap">NIGHT NOTE</text>'
        '<text x="160" y="193" text-anchor="middle" class="og-seal__num">%s</text>'
        '<text x="160" y="245" text-anchor="middle" class="og-seal__cap">夜航手记 · 长夜临空</text>'
        '</svg>'
    ) % ("".join(ticks), html.escape(number))


# --------------------------------------------------------------------------
# render + measure
# --------------------------------------------------------------------------

def make_cards():
    cards = [("home", home_html()), ("about", about_html())]
    for d in build.DOWNLOADS:
        cards.append(("download-" + d["slug"], download_html(d)))
    for i, n in enumerate(sorted(build.NOTES, key=lambda e: e["date_iso"], reverse=True)):
        cards.append(("note-" + n["slug"], note_html(n, i)))
    return cards


def launch_edge(pw):
    import os
    candidates = [os.environ.get("EDGE_PATH"),
                  r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                  r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return pw.chromium.launch(executable_path=candidate, headless=True)
    # Fall back to Playwright's own downloaded Chromium if it is installed.
    return pw.chromium.launch(headless=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", help="only render these cards (home, about, download-<slug>, note-<slug>)")
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright
    from PIL import Image

    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)

    handler = partial(QuietHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base_url = "http://127.0.0.1:%d/" % server.server_address[1]

    all_cards = make_cards()
    selected = [c for c in all_cards if not args.names or c[0] in args.names]
    if args.names:
        missing = set(args.names) - {c[0] for c in all_cards}
        if missing:
            print("Unknown card names:", ", ".join(sorted(missing)))
            return 2

    reports = []
    with sync_playwright() as pw:
        browser = launch_edge(pw)
        context = browser.new_context(viewport={"width": 1200, "height": 630}, device_scale_factor=1,
                                      reduced_motion="reduce", color_scheme="dark")
        page = context.new_page()
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: console_errors.append(str(exc)))

        for name, markup in selected:
            console_errors.clear()
            page.set_content(markup.replace("<head>", '<head><base href="' + base_url + '">'), wait_until="load")
            page.evaluate("() => document.fonts.ready.then(() => true)")
            page.wait_for_timeout(120)
            fonts = page.evaluate("() => ({status: document.fonts.status, size: document.fonts.size,"
                                  " loaded: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight)})")
            metrics = page.evaluate("""() => {
              const rect = el => { const r = el.getBoundingClientRect(); return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom), right: Math.round(r.right)}; };
              const fits = [...document.querySelectorAll('[data-fit]')].map(el => ({cls: el.className, ...rect(el)}));
              const ft = document.querySelector('.og-foot');
              const top = rect(ft);
              const all = [...document.querySelectorAll('.og-card *')].filter(el => {
                 if (el.closest('.og-stars') || el.closest('svg')) return false;
                 const r = el.getBoundingClientRect();
                 return r.width > 0 && (r.right > 1201 || r.left < -1 || r.bottom > 631);
              }).slice(0,8).map(el => el.className || el.tagName);
              return {fits, footTop: top.y, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
                      bodyScrollW: document.body.scrollWidth, bodyScrollH: document.body.scrollHeight, outliers: all};
            }""")
            problems = []
            if fonts["status"] != "loaded":
                problems.append("fonts not loaded")
            if console_errors:
                problems.append("console: " + " | ".join(console_errors))
            if metrics["scrollW"] > 1200 or metrics["scrollH"] > 630 or metrics["bodyScrollW"] > 1200 or metrics["bodyScrollH"] > 630:
                problems.append("document overflow %sx%s / %sx%s" % (metrics["scrollW"], metrics["scrollH"], metrics["bodyScrollW"], metrics["bodyScrollH"]))
            for f in metrics["fits"]:
                if f["bottom"] > metrics["footTop"] - 12:
                    problems.append("%s overlaps footer area (bottom %d, footer %d)" % (f["cls"], f["bottom"], metrics["footTop"]))
                if f["right"] > 1177:
                    problems.append("%s reaches right edge (%d)" % (f["cls"], f["right"]))
            if metrics["outliers"]:
                problems.append("elements outside card: %s" % ", ".join(metrics["outliers"]))
            raw = RAW / (name + ".png")
            page.screenshot(path=str(raw), type="png")
            out = OUT / (name + ".jpg")
            img = Image.open(raw).convert("RGB")
            if img.size != (1200, 630):
                problems.append("unexpected screenshot size %s" % (img.size,))
            img.save(out, "JPEG", quality=90, optimize=True, progressive=True)
            reports.append((name, out.stat().st_size, metrics, fonts, problems))
            print("%-24s %6.1f KB  fonts:%d  %s" % (name, out.stat().st_size / 1024, fonts["size"], "OK" if not problems else "PROBLEM"))
            if problems:
                for p in problems:
                    print("   !", p)
            for f in metrics["fits"]:
                print("      fit %-28s x=%4d y=%3d w=%4d h=%3d bottom=%3d right=%4d" % (
                    f["cls"].split(" ")[0], f["x"], f["y"], f["w"], f["h"], f["bottom"], f["right"]))
            print("      foot top", metrics["footTop"], "| fonts", ", ".join(fonts["loaded"][:6]))
        browser.close()
    server.shutdown()

    bad = [r for r in reports if r[4]]
    if bad:
        print("\n%d card(s) need attention." % len(bad))
        return 1
    print("\nAll %d OG cards are within bounds and fonts loaded." % len(reports))
    return 0


if __name__ == "__main__":
    sys.exit(main())
