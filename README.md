# olwege.github.io

my personal website: plain html and a bit of css, served as is by github pages.

## adding things

every page is edited by hand. copy an existing entry, change it, newest on top.

- **paper or talk:** a `<dt>`/`<dd>` pair in `publications.html` or `talks.html`
- **photo:** on a mac, run `./add-photo.sh scan.jpg`. it asks for city,
  country, year and note, resizes the scan into `photos/` (2400 px) and
  `photos/thumbs/` (900 px), and adds the photo to `photos.html` (sorted by
  year, newest first) and `feed.xml`.
  the viewer and the random photo on the home page pick it up by themselves.
- **feed:** for papers and talks, also copy an `<entry>` of the same kind to the top of `feed.xml`
  (an atom feed) and set the feed's `<updated>` to its date.

the header and footer are repeated in every page.