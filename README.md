# olwege.github.io

personal page, built with jekyll on github pages.

## .structure

```
index.md                    home: intro, cv, publications, presentations, theses
content/*.md                redirects from old urls (linked from the university page)
_bibliography/*.bib         the source of truth for all lists
_bibliography/build.py      turns the .bib files into _data/bibliography.json + the pdf
_bibliography/template.tex  layout of the pdf (cv style, pdflatex)
_includes/bibliography.html layout of a list on the website
files/docs/                 cv (wege_cv.pdf), bachelor thesis + poster, generated list
```

## .adding a publication, talk or thesis

1. add an entry to `_bibliography/publications.bib` (`@article` → journal articles,
   `@inproceedings` → conference proceedings, `@misc` → preprints),
   `presentations.bib` or `theses.bib`. the comments at the top of each file
   list the supported fields. write normal bibtex casing – the website
   lowercases everything, the pdf keeps it.
2. link only permanent identifiers: `doi`, `eprint` (arxiv) or `urn`. documents
   are not hosted here, except the bachelor thesis and its poster.
3. when a preprint is published: change `@misc` to `@article` or
   `@inproceedings`, add `journal`/`booktitle` and the `doi`.
4. push. the workflow in `.github/workflows/pages.yml` rebuilds the lists and the
   pdf (`files/docs/wege_publications.pdf`) and deploys the site.

one-time setup: repository settings → pages → build and deployment → source:
**github actions**.

to preview locally:

```sh
pip install bibtexparser==1.4.3      # once
python3 _bibliography/build.py       # json + pdf (pdf needs pdflatex + latexmk)
script/server                        # = build.py + bundle exec jekyll serve
```

the generated `_data/bibliography.json` and pdf are committed too, so the site
also renders with the classic "deploy from a branch" pages build – it just won't
regenerate them.

## .photos

analogue photos live in `files/photos/` and are listed in `_data/photos.yml`
(location, year, optional note). each page load picks a random one as
background, captioned "photo taken in <city> · see more", which
links to the gallery at `/photos/`.

```sh
pip install pillow                   # once
script/add-photo ~/scans/roll12_07.tif "lisbon, portugal" 2023 "kodak portra 400"
```

this resizes the scan (2400 px + a 900 px thumbnail) and adds the entry to the
top of `_data/photos.yml`. add `--no-background` for gallery-only photos
(portrait shots usually crop badly as background). `photo_style` in
`_config.yml` switches between `window` (photo fills the screen, page on top)
and `band` (photo strip above the page). with no photos listed, the site stays
plain white.

## .license

the footer links "cc by-nc-sa 4.0" (set in `_config.yml` → `license`). alternatives:

- **cc by-nc-sa 4.0** (current) – reuse with attribution, non-commercial only,
  and adaptations must be shared under the same license.
- **cc by 4.0** – anyone may reuse with attribution. common in academia,
  compatible with most funder open-access policies.
- **cc by-nc 4.0** – like the current one, but adaptations may use any license.
- **all rights reserved** – set `license:` to nothing and the footer shows just
  "© year oliver wege".

papers published with a publisher keep the publisher's license. the
recursive font is under the sil open font license (`assets/fonts/OFL.txt`).
