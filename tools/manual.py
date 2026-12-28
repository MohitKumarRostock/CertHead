"""Build a self-contained reading edition and a print edition of the MkDocs guide."""
import argparse
from base64 import b64encode
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
import markdown
from weasyprint import HTML
import yaml


ROOT = Path(__file__).resolve().parents[1]
CITATION = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
VERSION = CITATION["version"]
AUTHOR = " ".join(CITATION["authors"][0][k] for k in ("given-names", "family-names"))
NAV = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))["nav"]


def chapters():
    for group in NAV:
        for title, pages in group.items():
            if isinstance(pages, str):
                yield "Overview", title, pages
            else:
                for row in pages:
                    for short, filename in row.items():
                        yield title, short, filename


def content(filename):
    """Scope headings to chapters so repeated section names remain navigable."""
    stem = Path(filename).stem
    raw = (ROOT / "docs" / filename).read_text(encoding="utf-8")
    page = BeautifulSoup(markdown.markdown(raw, extensions=["meta", "md_in_html", "tables", "fenced_code", "toc"]), "html.parser")
    assert len(page.select("h1")) == 1, filename
    if stem == "index":
        page.h1.string = "Risk and privacy certificates for trustworthy AI"
    for element in page.select("[id]"):
        element["id"] = stem + "-" + element["id"]
    for link in page.select("a[href]"):
        name, _, anchor = link["href"].partition("#")
        if urlsplit(name).scheme or name.startswith("//"):
            continue
        if name.endswith(".md") or not name:
            target = Path(name).stem if name else stem
            link["href"] = "#" + target + ("-" + anchor if anchor else "")
    for img in page.select("img"):
        source = (ROOT / "docs" / img["src"]).resolve()
        if not source.is_relative_to(ROOT / "docs") or source.suffix != ".svg":
            raise ValueError("Only local SVG diagrams are supported")
        img["src"] = "data:image/svg+xml;base64," + b64encode(source.read_bytes()).decode("ascii")
    for table in page.select("table"):
        table["class"] = "cols-" + str(len(table.select("thead th")))
        table.wrap(page.new_tag("div", attrs={"class": "scroll"}))
    return str(page)


def motif():
    # A branching prediction rule. All geometry is drawn locally.
    paths, nodes = [], []
    for x, ys in [(25, [120]), (162, [60, 180]), (305, [30, 90, 150, 210])]:
        for j, y in enumerate(ys):
            if x != 25:
                x0 = 25 if x == 162 else 162
                y0 = 120 if x == 162 else 60 + (j // 2) * 120
                mid = (x + x0) // 2
                paths.append(f'<path d="M{x0} {y0} C{mid} {y0} {mid} {y} {x} {y}"/>')
            nodes.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#113643"/>')
    for j, y in enumerate((30, 90, 150, 210)):
        paths.append(f'<path d="M313 {y} H{408 + j*37}"/>')
        for i in range(6):
            color = "#ffbc77" if i == j + 1 else "#577c86"
            nodes.append(f'<circle cx="{408 + i*37}" cy="{y}" r="6" fill="{color}" stroke="none"/>')
    return ('<svg aria-hidden="true" viewBox="0 0 630 240" xmlns="http://www.w3.org/2000/svg">'
            '<g fill="none" stroke="#80d5c5" stroke-width="2.3">' + "".join(paths + nodes) + '</g></svg>')


def reader():
    blocks, toc, side = [], [], []
    prev = None
    for i, (group, short, name) in enumerate(chapters(), 1):
        stem = Path(name).stem
        if prev != group:
            toc.append(f"<h3>{group}</h3>")
            side.append(f"<strong>{group}</strong>")
            prev = group
        ref = f'<a href="#{stem}"><b>{i:02}</b>{escape(short)}</a>'
        toc.append(ref)
        side.append(ref)
        blocks.append(f'<section id="{stem}"><div class="kicker">{i:02} &nbsp; / &nbsp; {group}</div>'
                      f'{content(name)}<a class="back" href="#contents">Return to contents ↑</a></section>')
    css = (ROOT / "tools" / "manual.css").read_text(encoding="utf-8").replace("@VERSION@", VERSION)
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>CertHead | User and verification guide</title>
<meta name="author" content="{AUTHOR}"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="CertHead {VERSION} • Risk and Privacy Certificates for Trustworthy AI">
<style>{css}</style></head><body>
<nav aria-label="Chapters"><a href="#cover" class="brand">CertHead</a><span>VERSION {VERSION}</span>
{''.join(side)}</nav><main>
<header id="cover"><div class="eyebrow">User and verification guide</div>
<h1>CertHead</h1><div class="tagline">Risk and Privacy Certificates<br>for Trustworthy AI</div>
{motif()}
<div class="byline"><b>{AUTHOR}</b><br>Software and documentation</div>
<div class="edition">Version {VERSION} &nbsp; / &nbsp; Software release &nbsp; / &nbsp; 23 December 2026</div>
</header>
<div id="contents"><div class="kicker">Guide to this edition</div><h1>Contents</h1>
{''.join(toc)}
<aside><b>Scientific basis</b><br>Mohit Kumar and Somayeh Kargaran (2026).
<a href="https://arxiv.org/abs/2612.36569v1">Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework</a>.
The last chapter explains how to cite the software separately.</aside></div>
{''.join(blocks)}</main></body></html>"""
    check = BeautifulSoup(doc, "html.parser")
    ids = [t["id"] for t in check.select("[id]")]
    assert len(ids) == len(set(ids)), "Duplicate destination"
    for tag in check.select('a[href^="#"]'):
        assert tag["href"][1:] in ids, tag["href"]
    return doc


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "dist" / "manual", help="Directory for both editions")
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    html = reader()
    title = f"CertHead_{VERSION}_Manual"
    (out / (title + ".html")).write_text(html, encoding="utf-8")
    rendered = HTML(string=html).render()
    rendered.write_pdf(out / (title + ".pdf"))
    print(f"Built {title} as standalone HTML and {len(rendered.pages)} PDF pages.")


if __name__ == "__main__":
    main()
