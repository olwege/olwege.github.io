# olwege.github.io

my personal website: plain html and a bit of css, served as is by github pages.

## adding things

every page is edited by hand. copy an existing entry, change it, newest on top.

- **paper or talk:** a `<dt>`/`<dd>` pair in `publications.html` or `talks.html`
- **photo:** resize the scan, e.g. on a mac

  ```sh
  sips -Z 2400 scan.jpg --out photos/lisbon-2023-1.jpg
  sips -Z 900  scan.jpg --out photos/thumbs/lisbon-2023-1.jpg
  ```

  then copy a `<figure>` in `photos.html`. the viewer and the random photo on
  the home page pick it up by themselves.
- **feed:** also copy an `<entry>` of the same kind to the top of `feed.xml`
  (an atom feed) and set the feed's `<updated>` to its date.

the header and footer are repeated in every page.
