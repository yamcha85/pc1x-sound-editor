#!/usr/bin/env python3
"""Produce bounded metadata from Kurzweil's official PC1X update README.

No redistribution of the full HTML file or firmware binaries; outputs only
short relevant observations and revision labels for offline research.
"""
from __future__ import annotations
import argparse
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import zipfile

KEYWORDS = ("soundware", "sound engine", "program", "preset", "bank",
            "flashrom", "firmware", "update", "2006", "version", "sysex")

class TextCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.current = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in ("script", "style"):
            self.skip += 1
        if tag.lower() in ("p", "li", "div", "br", "tr", "h1", "h2", "h3", "h4"):
            self.flush()

    def handle_endtag(self, tag):
        if tag.lower() in ("script", "style"):
            self.skip = max(self.skip - 1, 0)
        if tag.lower() in ("p", "li", "div", "tr", "h1", "h2", "h3", "h4"):
            self.flush()

    def handle_data(self, text):
        if not self.skip:
            self.current.append(text)

    def flush(self):
        data = re.sub(r"\s+", " ", " ".join(self.current)).strip()
        if data:
            self.blocks.append(data)
        self.current = []


def summarize_html(html: str) -> dict:
    parser = TextCollector()
    parser.feed(html)
    parser.flush()
    matches = {}
    for keyword in KEYWORDS:
        hits = [block for block in parser.blocks if keyword in block.lower()]
        matches[keyword] = {"matching_blocks": len(hits),
                            "excerpts": [h[:160] for h in hits[:3]]}
    return {
        "source": "PC1X-README.html from official PC1X_COMB202.zip",
        "total_text_blocks": len(parser.blocks),
        "keyword_coverage": matches,
        "warning": "Short HTML excerpts are contextual evidence, not disassembly."
    }


def analyze(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        html_names = [name for name in archive.namelist()
                      if name.lower().endswith((".html", ".htm"))]
        return {"files": {
            name: summarize_html(archive.read(name).decode("utf-8", "replace"))
            for name in html_names
        }}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    report = json.dumps(analyze(args.archive), indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report)

if __name__ == "__main__":
    main()
