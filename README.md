# olwege.github.io

plain html, no build step. github pages serves the files as they are
(`.nojekyll` switches jekyll off).

```
index.html          home
publications.html   journal articles, conference proceedings, preprints, theses
talks.html
photos.html
style.css
photo.js            random photo on the home page, taken from photos.html
viewer.html         full-width photo viewer (viewer.html#name), uses viewer.js
files/              cv, bachelor thesis, poster
photos/             full size (2400 px) and thumbs/ (900 px)
```

the header and footer are the same in every page – change them in all five
(including viewer.html).
the heading of a subpage reads like a path: `oliver wege / talks`.

## adding a publication or talk

copy an existing `<dt>` (the year) and `<dd>` (the entry) pair and edit it.
the newest entry goes on top. link only permanent identifiers (doi, arxiv, urn).

when a preprint gets published, move its `<dt>`/`<dd>` from "preprints" to
"journal articles" (or a new "conference proceedings" section) and replace the
arxiv link with the doi.

## adding a photo

make a 2400 px and a 900 px version of the scan, e.g. on a mac:

```sh
sips -Z 2400 scan.jpg --out photos/lisbon-2023-1.jpg
sips -Z 900  scan.jpg --out photos/thumbs/lisbon-2023-1.jpg
```

then copy a `<figure>` in `photos.html` (newest at the top) and adjust the
name in the link (`viewer.html#lisbon-2023-1`) and image, the size, location,
year and note (the `<i>` line). the viewer and the random photo on the home
page pick up these figures automatically.
