#!/usr/bin/env python3
"""Build the six small WOFF2 font files the site loads.

    python tools/subset_fonts.py [--src .cache/fonts-src]

Collects every character used by templates, content and scripts, keeps only
those glyphs, pins the variable fonts to the weights the design uses and writes
compressed WOFF2 files to assets/fonts/.

The original fonts are free software under the SIL Open Font License 1.1.
If the source .ttf files are missing, they are downloaded once from the Google
Fonts repository into .cache/fonts-src (this takes a minute; requires internet).
Requires:  pip install fonttools brotli

Re-run this whenever you add wording with characters that are not yet in the
subset, otherwise the browser falls back to a system font for those glyphs.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
LICENSES = OUT / "licenses"
DEFAULT_SRC = ROOT / ".cache" / "fonts-src"

RAW = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
SOURCE_FILES = {
    "NotoSerifSC-VF.ttf": "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "NotoSansSC-VF.ttf": "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "CormorantGaramond-VF.ttf": "cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
    "CormorantGaramond-Italic-VF.ttf": "cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf",
    "IBMPlexMono-Regular.ttf": "ibmplexmono/IBMPlexMono-Regular.ttf",
    "IBMPlexMono-Medium.ttf": "ibmplexmono/IBMPlexMono-Medium.ttf",
    "OFL-NotoSerifSC.txt": "notoserifsc/OFL.txt",
    "OFL-NotoSansSC.txt": "notosanssc/OFL.txt",
    "OFL-CormorantGaramond.txt": "cormorantgaramond/OFL.txt",
    "OFL-IBMPlexMono.txt": "ibmplexmono/OFL.txt",
}

# (output file, source file, wght or None for a static font)
JOBS = [
    ("noto-serif-sc-600.woff2", "NotoSerifSC-VF.ttf", 600),
    ("noto-sans-sc-400.woff2", "NotoSansSC-VF.ttf", 400),
    ("noto-sans-sc-600.woff2", "NotoSansSC-VF.ttf", 600),
    ("cormorant-garamond-italic-500.woff2", "CormorantGaramond-Italic-VF.ttf", 500),
    ("ibm-plex-mono-400.woff2", "IBMPlexMono-Regular.ttf", None),
    ("ibm-plex-mono-500.woff2", "IBMPlexMono-Medium.ttf", None),
]

EXTRA = (
    " 0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
    "，。、；：？！“”‘’（）《》〈〉【】「」『』…—–·•°′″×÷±≈≤≥→←↑↓↗↘↖↙✦✧◦●○◆◇◎▪▫★☆✓✕✗−‑‒"
    "　\u00a0"
)


def ensure_sources(src: Path):
    missing = [name for name in SOURCE_FILES if not (src / name).exists()]
    if not missing:
        return
    src.mkdir(parents=True, exist_ok=True)
    for name in missing:
        print("Downloading", name)
        req = urllib.request.Request(RAW + SOURCE_FILES[name], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=240) as response:
            (src / name).write_bytes(response.read())


def collect_chars(src: Path) -> str:
    """Every character in the editable sources (templates, content, code)."""
    files = []
    for folder in ("content", "templates", "assets/js", "assets/css", "tools"):
        if (ROOT / folder).exists():
            files += [p for p in (ROOT / folder).rglob("*") if p.is_file() and p.suffix in {".html", ".json", ".js", ".css", ".py"}]
    files.append(ROOT / "build.py")
    chars = set(EXTRA)
    for path in files:
        if path.name == "subset_fonts.py":
            continue
        chars |= set(path.read_text("utf-8", errors="ignore"))
    # Drop control characters and the private-use glyphs that some icon fonts use.
    chars = {c for c in chars if c.isprintable() or c in "\u00a0\u3000"}
    return "".join(sorted(chars))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", default=str(DEFAULT_SRC), help="folder holding the source TTF files")
    args = parser.parse_args()
    src = Path(args.src).resolve()
    ensure_sources(src)
    OUT.mkdir(parents=True, exist_ok=True)
    LICENSES.mkdir(parents=True, exist_ok=True)
    for name in SOURCE_FILES:
        if name.startswith("OFL-"):
            shutil.copyfile(src / name, LICENSES / name)

    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    text = collect_chars(src)
    print("Characters kept: %d" % len(text))

    for out_name, source_name, weight in JOBS:
        font = TTFont(src / source_name)
        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = ["*"]
        options.name_IDs = ["*"]
        options.name_legacy = True
        options.recalc_timestamp = False
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(text=text)
        subsetter.subset(font)
        if weight is not None and "fvar" in font:
            instantiateVariableFont(font, {"wght": weight}, inplace=True, updateFontNames=True)
        font.flavor = "woff2"
        dest = OUT / out_name
        font.save(dest)
        font.close()
        after = TTFont(dest)
        print("  %-42s %6.1f KB  (%d glyphs)" % (out_name, dest.stat().st_size / 1024, len(after.getGlyphOrder())))
        after.close()

    print("Fonts written to", OUT)
    print("Licences copied to", LICENSES)


if __name__ == "__main__":
    sys.exit(main())
