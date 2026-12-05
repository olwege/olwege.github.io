#!/usr/bin/env python3
"""build the publication lists from the .bib files in this folder.

outputs
  _data/bibliography.json          read by jekyll (_includes/bibliography.html)
  files/docs/wege_publications.pdf  typeset list (needs xelatex + latexmk)

usage (from the repository root)
  python3 _bibliography/build.py            # json + pdf
  python3 _bibliography/build.py --no-pdf   # json only

requires: pip install bibtexparser==1.4.3
"""

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import bibtexparser
from bibtexparser.bparser import BibTexParser
from bibtexparser.customization import convert_to_unicode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
JSON_OUT = ROOT / "_data" / "bibliography.json"
PDF_OUT = ROOT / "files" / "docs" / "wege_publications.pdf"

SITE_URL = "https://olwege.github.io"   # used to make links in the pdf absolute
OWNER = "oliver wege"
ME = ("wege", "o")                      # (last name, first initial) to highlight

MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()

# link fields, in display order: bib field -> label
LINK_FIELDS = [("pdf", "pdf"), ("slides", "slides"), ("poster", "poster"),
               ("doi", "doi"), ("url", "link"), ("web", "more")]

THESIS_TYPES = {"thesis", "mastersthesis", "phdthesis", "bachelorsthesis"}


# --------------------------------------------------------------------- parsing

def load(name):
    path = HERE / f"{name}.bib"
    parser = BibTexParser(common_strings=True, ignore_nonstandard_types=False)
    parser.customization = convert_to_unicode
    with path.open(encoding="utf-8") as fh:
        return bibtexparser.load(fh, parser=parser).entries


def clean(text):
    """strip bibtex braces / whitespace and lowercase for display."""
    text = re.sub(r"[{}]", "", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text.lower()


def parse_date(entry):
    """return (year, month, day) as ints (0 if unknown)."""
    raw = entry.get("date", "").strip()
    m = re.match(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", raw)
    if m:
        return tuple(int(g) if g else 0 for g in m.groups())
    year = int(re.sub(r"\D", "", entry.get("year", "")) or 0)
    month = entry.get("month", "").strip().lower()[:3]
    month = MONTHS.index(month) + 1 if month in MONTHS else (
        int(month) if month.isdigit() else 0)
    return (year, month, 0)


def split_names(field):
    names = []
    for raw in re.split(r"\s+and\s+", clean(field)) if field else []:
        if "," in raw:
            last, first = [p.strip() for p in raw.split(",", 1)]
        else:
            parts = raw.split()
            last, first = parts[-1], " ".join(parts[:-1])
        initials = " ".join(
            "-".join(p[0] + "." for p in word.split("-") if p)
            for word in first.split())
        name = f"{initials} {last}".strip()
        me = last == ME[0] and first[:1] == ME[1]
        names.append({"name": name, "me": me})
    return names


def absolute(url):
    return SITE_URL + url if url.startswith("/") else url


def links(entry):
    out = []
    for field, label in LINK_FIELDS:
        val = entry.get(field, "").strip()
        if not val:
            continue
        if field == "doi":
            val = "https://doi.org/" + re.sub(r"^https?://(dx\.)?doi\.org/", "", val)
        out.append({"label": label, "url": val})
    return out


def details(entry, kind, date):
    """the grey line under the title: venue, type, date …"""
    g = lambda f: clean(entry.get(f, ""))
    parts = []
    if kind == "article":
        vol = g("volume") + (f"({g('number')})" if g("number") else "")
        parts += [g("journal"), vol, ("pp. " + g("pages").replace("--", "–")) if g("pages") else ""]
    elif kind == "inproceedings":
        parts += [g("booktitle"), g("organization") or g("publisher"), g("address"),
                  ("pp. " + g("pages").replace("--", "–")) if g("pages") else ""]
    elif kind in ("talk", "poster"):
        when = f"{date[2]} {MONTHS[date[1] - 1]}" if date[2] and date[1] else (
            MONTHS[date[1] - 1] if date[1] else "")
        parts += [kind, g("eventtitle") or g("howpublished"), g("venue") or g("address"), when]
    else:  # thesis
        sup = split_names(entry.get("supervisor", ""))
        parts += [g("type") or kind.replace("thesis", " thesis").strip(),
                  g("school") or g("institution"),
                  ("supervised by " + ", ".join(n["name"] for n in sup)) if sup else ""]
    if g("language") and g("language") != "english":
        parts.append(f"in {g('language')}")
    if g("note"):
        parts.append(g("note"))
    # no-break space before the dot, so a line never starts with "·"
    return "\u00a0· ".join(p for p in parts if p)


def to_item(entry, kind):
    date = parse_date(entry)
    return {
        "key": entry["ID"],
        "kind": kind,
        "year": date[0] or "",
        "sort": "%04d-%02d-%02d" % date,
        "title": clean(entry.get("title")),
        "authors": split_names(entry.get("author", "")),
        "details": details(entry, kind, date),
        "links": links(entry),
    }


def newest_first(items):
    return sorted(items, key=lambda i: (i["sort"], i["key"]), reverse=True)


def build_data():
    pubs = load("publications")
    data = {
        "journal_articles": newest_first(
            to_item(e, "article") for e in pubs if e["ENTRYTYPE"] == "article"),
        "conference_proceedings": newest_first(
            to_item(e, "inproceedings") for e in pubs if e["ENTRYTYPE"] == "inproceedings"),
        "presentations": newest_first(
            to_item(e, clean(e.get("type")) or "talk") for e in load("presentations")),
        "theses": newest_first(
            to_item(e, "thesis") for e in load("theses") if e["ENTRYTYPE"] in THESIS_TYPES),
    }
    unknown = [e["ID"] for e in pubs if e["ENTRYTYPE"] not in ("article", "inproceedings")]
    if unknown:
        print("warning: ignored publications (use @article or @inproceedings):",
              ", ".join(unknown), file=sys.stderr)
    return data


# ------------------------------------------------------------------------ latex

TEX_SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$",
               "&": r"\&", "#": r"\#", "^": r"\^{}", "_": r"\_", "%": r"\%",
               "~": r"\textasciitilde{}"}


def tex(text):
    return "".join(TEX_SPECIAL.get(c, c) for c in str(text))


def tex_item(item, show_authors=True):
    lines = [r"\needspace{5\baselineskip}",
             rf"\item[{item['year']}] {{\bfseries {tex(item['title'])}}}"]
    if show_authors and item["authors"]:
        names = [rf"\me{{{tex(a['name'])}}}" if a["me"] else tex(a["name"])
                 for a in item["authors"]]
        lines.append(r"\\ " + ", ".join(names))
    lines.append(r"\\ {\color{grey}" + tex(item["details"]) + "}")
    if item["links"]:
        lines.append(r"\\ " + " ".join(
            rf"\href{{{tex(absolute(l['url']))}}}{{\color{{accent}}[{tex(l['label'])}]}}" for l in item["links"]))
    return "\n".join(lines)


def tex_section(title, items, show_authors=True, level="section"):
    if not items:
        return ""
    body = "\n\n".join(tex_item(i, show_authors) for i in items)
    return (rf"\{level}*{{.{tex(title)}}}" "\n"
            r"\begin{biblist}" "\n" f"{body}\n" r"\end{biblist}" "\n")


def build_tex(data):
    pubs = (tex_section("journal articles", data["journal_articles"], level="subsection")
            + tex_section("conference proceedings", data["conference_proceedings"], level="subsection"))
    body = ""
    if pubs:
        body += r"\section*{.publications}" "\n" + pubs
    body += tex_section("presentations", data["presentations"])
    body += tex_section("theses", data["theses"], show_authors=False)
    template = (HERE / "template.tex").read_text(encoding="utf-8")
    return (template
            .replace("%%FONTPATH%%", (HERE / "fonts").as_posix() + "/")
            .replace("%%OWNER%%", tex(OWNER))
            .replace("%%SITE%%", tex(SITE_URL))
            .replace("%%SITESHORT%%", tex(SITE_URL.split("://")[-1]))
            .replace("%%DATE%%", dt.date.today().strftime("%d %b %Y").lower())
            .replace("%%BODY%%", body))


def build_pdf(data):
    if not shutil.which("latexmk") or not shutil.which("xelatex"):
        print("warning: latexmk/xelatex not found – skipping pdf", file=sys.stderr)
        return False
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "publications.tex"
        src.write_text(build_tex(data), encoding="utf-8")
        res = subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode",
                              "-halt-on-error", src.name],
                             cwd=tmp, capture_output=True, text=True)
        if res.returncode != 0:
            print(res.stdout[-3000:], file=sys.stderr)
            raise SystemExit("error: latex build failed")
        PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(Path(tmp) / "publications.pdf", PDF_OUT)
    return True


# ------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-pdf", action="store_true", help="only write the json data")
    args = ap.parse_args()

    data = build_data()
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {JSON_OUT.relative_to(ROOT)}")
    if not args.no_pdf and build_pdf(data):
        print(f"wrote {PDF_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
