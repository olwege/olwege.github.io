#!/bin/bash
# adds a photo to the website: resizes the scan into photos/ and photos/thumbs/,
# puts a <figure> on top of photos.html and an <entry> on top of feed.xml.
# usage (on a mac, from the website folder): ./add-photo.sh scan.jpg
set -e
cd "$(dirname "$0")"

scan="$1"
if [ -z "$scan" ]; then read -r -p "scan file: " scan; fi
scan="${scan/#\~/$HOME}"
[ -f "$scan" ] || { echo "no such file: $scan"; exit 1; }

read -r -p "city (e.g. düsseldorf): " city
read -r -p "country (e.g. germany): " country
read -r -p "year [$(date +%Y)]: " year
year="${year:-$(date +%Y)}"
read -r -p "note (e.g. painted wall ad in pempelfort): " note

# everything lowercase, like the rest of the site
lower() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]'; }
city="$(lower "$city")"; country="$(lower "$country")"; note="$(lower "$note")"

# file name: düsseldorf 2026 -> duesseldorf-2026-1 (next free number)
slug="$(printf '%s' "$city" | sed 's/ä/ae/g; s/ö/oe/g; s/ü/ue/g; s/ß/ss/g' \
  | LC_ALL=C sed 's/[^a-z0-9]/-/g; s/--*/-/g; s/^-//; s/-$//')"
n=1
while [ -e "photos/$slug-$year-$n.jpg" ]; do n=$((n + 1)); done
name="$slug-$year-$n"

# html text: & < > written as &amp; &lt; &gt;
esc() { printf '%s' "$1" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g'; }
place="$(esc "$city, $country, $year")"
note="$(esc "$note")"

echo
echo "  file:  photos/$name.jpg"
echo "  text:  $place"
echo "         $note"
read -r -p "add it? [y/n] " ok
[ "$ok" = y ] || { echo "nothing changed."; exit 0; }

sips -Z 2400 "$scan" --out "photos/$name.jpg" >/dev/null
sips -Z 900 "$scan" --out "photos/thumbs/$name.jpg" >/dev/null
w="$(sips -g pixelWidth "photos/thumbs/$name.jpg" | awk '/pixelWidth/ {print $2}')"
h="$(sips -g pixelHeight "photos/thumbs/$name.jpg" | awk '/pixelHeight/ {print $2}')"

# now, e.g. 2026-12-21T12:30:00+01:00
now="$(date +%Y-%m-%dT%H:%M:%S%z | sed 's/\(..\)$/:\1/')"
site="https://olwege.github.io"

figure="<figure>
<a href=\"viewer.html#$name\"><img src=\"photos/thumbs/$name.jpg\" width=\"$w\" height=\"$h\" alt=\"$place\" loading=\"lazy\"></a>
<figcaption>$place<br>
<i>$note</i></figcaption>
</figure>
"

# inside the feed the html is escaped once more
html="<p><a href=\"$site/viewer.html#$name\"><img src=\"$site/photos/thumbs/$name.jpg\" width=\"$w\" height=\"$h\" alt=\"$place\"></a></p>
<p>$place<br>
<i>$note</i></p>"
html="$(printf '%s' "$html" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g; s/"/\&quot;/g')"

entry="<entry>
<title>new photo from $(esc "$city")</title>
<link href=\"$site/viewer.html#$name\"/>
<id>$site/viewer.html#$name</id>
<published>$now</published>
<updated>$now</updated>
<content type=\"html\">$html</content>
<media:thumbnail url=\"$site/photos/thumbs/$name.jpg\" width=\"$w\" height=\"$h\"/>
</entry>
"

# puts a block of text before the first line that matches a pattern
insert_before() { # file pattern block
  printf '%s\n' "$3" > .block
  awk -v pat="$2" 'FNR == NR { b = b $0 "\n"; next }
    !done && $0 ~ pat { printf "%s", b; done = 1 } { print }' .block "$1" > .new
  mv .new "$1"; rm .block
}

insert_before photos.html '^<figure>' "$figure"

# sort the gallery by year, newest first. photos of the same year keep their
# order, so the new one is the first of its year. the year comes from the name.
awk '
  function year(s) {
    if (match(s, /-[0-9][0-9][0-9][0-9]-[0-9]+"/)) return substr(s, RSTART + 1, 4)
    return 0
  }
  !started && /^<figure>/ { started = 1 }
  !started { pre = pre $0 "\n"; next }
  post != "" || (!inside && $0 != "" && !/^<figure>/) { post = post $0 "\n"; next }
  /^<figure>/ { inside = 1; n++; block[n] = "" }
  inside { block[n] = block[n] $0 "\n" }
  /^<\/figure>/ { inside = 0; key[n] = year(block[n]) }
  END {
    for (i = 2; i <= n; i++) {        # insertion sort, keeps equal years in order
      b = block[i]; k = key[i]
      for (j = i - 1; j >= 1 && key[j] + 0 < k + 0; j--) { block[j + 1] = block[j]; key[j + 1] = key[j] }
      block[j + 1] = b; key[j + 1] = k
    }
    printf "%s", pre
    for (i = 1; i <= n; i++) printf "%s%s", block[i], (i < n ? "\n" : "")
    printf "%s", post
  }' photos.html > .new && mv .new photos.html
insert_before feed.xml '^<entry>' "$entry"
# the feed's own <updated> is the first one in the file
awk -v now="$now" '!done && /^<updated>/ { print "<updated>" now "</updated>"; done = 1; next }
  { print }' feed.xml > .new && mv .new feed.xml

echo
echo "added $name. have a look, then:"
echo "  git add photos photos.html feed.xml && git commit -m \"add $name\" && git push"