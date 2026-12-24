#!/usr/bin/env python3
"""Verifica conflitos entre sitemap.xml, robots.txt e a meta robots das paginas."""
from pathlib import Path
from urllib.parse import urlparse
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [loc.text.strip() for loc in tree.findall(".//sm:loc", ns) if loc.text]

    disallow = []
    for line in (ROOT / "robots.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*Disallow:\s*(\S+)", line, re.IGNORECASE)
        if m:
            disallow.append(m.group(1))

    problems = []
    for url in urls:
        path = urlparse(url).path
        rel = path.lstrip("/") or "index.html"
        target = ROOT / rel
        if not target.is_file():
            problems.append(f"{url}: arquivo nao encontrado ({rel})")
            continue
        html = target.read_text(encoding="utf-8")
        for tag in re.findall(r'<meta\b[^>]*name=["\']robots["\'][^>]*>', html, re.IGNORECASE):
            if re.search(r"noindex", tag, re.IGNORECASE):
                problems.append(f"{url}: esta no sitemap mas tem meta robots noindex")
                break
        if path in disallow:
            problems.append(f"{url}: esta no sitemap mas esta bloqueada no robots.txt")

    if problems:
        print("FALHA: conflitos de indexacao encontrados:")
        for p in problems:
            print(f" - {p}")
        return 1

    print(f"OK: {len(urls)} URLs do sitemap sem noindex e nao bloqueadas no robots.txt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
