#!/usr/bin/env python3
"""build the publication lists from the .bib files in this folder.

outputs
  _data/bibliography.json           read by jekyll (_includes/bibliography.html)
  files/docs/wege_publications.pdf  typeset list in cv style (pdflatex + latexmk)

usage (from the repository root)
  python3 _bibliography/build.py            # json + pdf
  python3 _bibliography/build.py --no-pdf   # json only

requires: pip install bibtexparser==1.4.3
"""

import argparse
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

SITE_URL = "https://olwege.github.io"   # makes local links in the pdf absolute
OWNER = "Oliver Wege"
EMAIL = "wege@cats.rwth-aachen.de"
ORCID = "0009-0003-9177-4131"
ME = ("wege", "o")                      # (last name, first initial) to highlight

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
THESIS_TYPES = {"thesis", "mastersthesis", "phdthesis", "bachelorsthesis"}
PREPRINT_TYPES = {"misc", "unpublished", "online", "preprint"}


# --------------------------------------------------------------------- parsing

def load(name):
    parser = BibTexParser(common_strings=True, ignore_nonstandard_types=False)
    parser.customization = convert_to_unicode
    with (HERE / f"{name}.bib").open(encoding="utf-8") as fh:
        return bibtexparser.load(fh, parser=parser).entries


def clean(text):
    """strip bibtex braces and extra whitespace (keeps the original casing)."""
    text = re.sub(r"[{}]", "", text or "")
    return re.sub(r"\s+", " ", text).strip()


def field(entry, name):
    return clean(entry.get(name, ""))


def parse_date(entry):
    """(year, month, day) as ints, 0 where unknown."""
    m = re.match(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", field(entry, "date"))
    if m:
        return tuple(int(g) if g else 0 for g in m.groups())
    year = int(re.sub(r"\D", "", field(entry, "year")) or 0)
    month = field(entry, "month").lower()[:3]
    months = [m.lower() for m in MONTHS]
    month = months.index(month) + 1 if month in months else (int(month) if month.isdigit() else 0)
    return (year, month, 0)


def split_names(text):
    """'Last, First and ...' → [{'name': 'F. Last', 'me': bool}]"""
    names = []
    for raw in re.split(r"\s+and\s+", clean(text)) if text else []:
        if "," in raw:
            last, first = [p.strip() for p in raw.split(",", 1)]
        else:
            parts = raw.split()
            last, first = parts[-1], " ".join(parts[:-1])
        initials = " ".join("-".join(p[0] + "." for p in word.split("-") if p)
                            for word in first.split())
        names.append({"name": f"{initials} {last}".strip(),
                      "me": last.lower() == ME[0] and first[:1].lower() == ME[1]})
    return names


def links(entry):
    """[{'label', 'url', 'id'}] – id is the human-readable identifier for the pdf."""
    out = []
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", field(entry, "doi"))
    if doi:
        out.append({"label": "doi", "url": "https://doi.org/" + doi, "id": "doi:" + doi})
    eprint = field(entry, "eprint")
    if eprint:
        out.append({"label": "arxiv", "url": "https://arxiv.org/abs/" + eprint,
                    "id": "arXiv:" + eprint})
    urn = field(entry, "urn")
    if urn:
        out.append({"label": "urn", "url": "https://nbn-resolving.org/" + urn, "id": urn})
    for name, label in (("pdf", "pdf"), ("poster", "poster"), ("slides", "slides"), ("url", "link")):
        val = field(entry, name)
        if val:
            out.append({"label": label, "url": val, "id": label.upper() if label == "pdf" else label.capitalize()})
    return out


def details(entry, kind, preprint):
    """the venue line, as a list of parts (original casing)."""
    g = lambda f: field(entry, f)
    pages = g("pages").replace("--", "–")
    if kind == "article" and not preprint:
        vol = g("volume") + (f"({g('number')})" if g("number") else "")
        parts = [g("journal"), ", ".join(p for p in (vol, pages) if p)]
    elif kind == "inproceedings":
        parts = [g("booktitle"), g("organization") or g("publisher"), g("address"),
                 ("pp. " + pages) if pages else ""]
    elif preprint:
        parts = ["Preprint", g("howpublished") or g("journal")]
    elif kind in ("talk", "poster"):
        parts = [kind.capitalize(), g("eventtitle") or g("howpublished"), g("venue") or g("address")]
    else:  # thesis
        parts = [g("type") or kind.capitalize(), g("school") or g("institution")]
    if g("language") and g("language").lower() != "english":
        parts.append("in " + g("language").capitalize())
    if g("note"):
        parts.append(g("note"))
    return [p for p in parts if p]


def date_label(date, with_day):
    y, m, d = date
    if not y:
        return ""
    if m and d and with_day:
        return f"{d} {MONTHS[m - 1]} {y}"
    if m:
        return f"{MONTHS[m - 1]} {y}"
    return str(y)


def to_item(entry, kind, preprint=False):
    date = parse_date(entry)
    title = field(entry, "title")
    authors = split_names(entry.get("author", ""))
    parts = details(entry, kind, preprint)
    return {
        "key": entry["ID"],
        "kind": "preprint" if preprint else kind,
        "year": date[0] or "",
        "sort": "%04d-%02d-%02d" % date,
        # lowercase strings for the website
        "title": title.lower(),
        "authors": [{"name": a["name"].lower(), "me": a["me"]} for a in authors],
        "details": ", ".join(p.lower() for p in parts),
        "links": [{"label": l["label"], "url": l["url"]} for l in links(entry)],
        # original casing for the pdf
        "raw": {
            "title": title,
            "authors": authors,
            "details": parts,
            "date": date_label(date, with_day=kind in ("talk", "poster")),
            "links": links(entry),
        },
    }


def newest_first(items):
    return sorted(items, key=lambda i: (i["sort"], i["key"]), reverse=True)


def build_data():
    pubs = load("publications")
    journal, proceedings, preprints, ignored = [], [], [], []
    for e in pubs:
        t = e["ENTRYTYPE"]
        if t in PREPRINT_TYPES:
            preprints.append(to_item(e, "article", preprint=True))
        elif t == "article":
            journal.append(to_item(e, "article"))
        elif t == "inproceedings":
            proceedings.append(to_item(e, "inproceedings"))
        else:
            ignored.append(e["ID"])
    if ignored:
        print("warning: ignored publications (use @article, @inproceedings or @misc):",
              ", ".join(ignored), file=sys.stderr)
    return {
        "journal_articles": newest_first(journal),
        "conference_proceedings": newest_first(proceedings),
        "preprints": newest_first(preprints),
        "presentations": newest_first(
            to_item(e, field(e, "type").lower() or "talk") for e in load("presentations")),
        "theses": newest_first(
            to_item(e, "thesis") for e in load("theses") if e["ENTRYTYPE"] in THESIS_TYPES),
    }


# ------------------------------------------------------------------------ latex

TEX_SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$",
               "&": r"\&", "#": r"\#", "^": r"\^{}", "_": r"\_", "%": r"\%",
               "~": r"\textasciitilde{}", " ": "~"}


def tex(text):
    return "".join(TEX_SPECIAL.get(c, c) for c in str(text))


def tex_name(name):
    return tex(name).replace(". ", ".~")


def tex_item(item, show_authors=True):
    r = item["raw"]
    lines = []
    if show_authors and r["authors"]:
        names = [rf"\underline{{{tex_name(a['name'])}}}" if a["me"] else tex_name(a["name"])
                 for a in r["authors"]]
        lines.append(r"{\slshape " + ", ".join(names) + "}")
    if r["details"]:
        lines.append(tex(", ".join(r["details"])) + ".")
    if r["links"]:
        lines.append(r"{\small " + r" \quad ".join(
            rf"\href{{{tex(SITE_URL + l['url'] if l['url'].startswith('/') else l['url'])}}}{{{tex(l['id'])}}}"
            for l in r["links"]) + "}")
    body = r"\\ ".join(lines)
    return rf"\pubitem{{{tex(r['title'])}}}{{{body}}}{{{tex(r['date'])}}}"


def tex_section(title, items, show_authors=True):
    if not items:
        return ""
    return rf"\cvsection{{{tex(title)}}}" "\n\n" + "\n\n".join(
        tex_item(i, show_authors) for i in items) + "\n"


def build_tex(data):
    body = (tex_section("Journal Articles", data["journal_articles"])
            + tex_section("Conference Proceedings", data["conference_proceedings"])
            + tex_section("Preprints", data["preprints"])
            + tex_section("Presentations", data["presentations"])
            + tex_section("Theses", data["theses"], show_authors=False))
    template = (HERE / "template.tex").read_text(encoding="utf-8")
    return (template
            .replace("%%NAME%%", tex(OWNER))
            .replace("%%EMAIL%%", tex(EMAIL))
            .replace("%%ORCID%%", tex(ORCID))
            .replace("%%SITE%%", tex(SITE_URL))
            .replace("%%SITESHORT%%", tex(SITE_URL.split("://")[-1]))
            .replace("%%BODY%%", body))


def build_pdf(data):
    if not shutil.which("latexmk") or not shutil.which("pdflatex"):
        print("warning: latexmk/pdflatex not found – skipping pdf", file=sys.stderr)
        return False
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "publications.tex"
        src.write_text(build_tex(data), encoding="utf-8")
        res = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode",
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
    ap.add_argument("--tex", action="store_true", help="print the generated .tex and exit")
    args = ap.parse_args()

    data = build_data()
    if args.tex:
        print(build_tex(data))
        return
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {JSON_OUT.relative_to(ROOT)}")
    if not args.no_pdf and build_pdf(data):
        print(f"wrote {PDF_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
