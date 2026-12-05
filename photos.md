---
layout: default
title: photos
description: analogue photography, my small gallery
permalink: /photos/
---

{% assign photos = site.data.photos %}
{%- if photos.size > 0 -%}
<div class="gallery">
{%- for p in photos %}
{%- if p.thumb %}{% assign src = '/files/photos/thumbs/' | append: p.thumb %}{% else %}{% assign src = '/files/photos/' | append: p.file %}{% endif %}
<figure class="gallery-item">
<a href="{{ '/files/photos/' | append: p.file | relative_url }}"><img src="{{ src | relative_url }}" alt="photo taken in {{ p.location }}, {{ p.year }}" loading="lazy"></a>
<figcaption><span class="gallery-label">{{ p.location }}, {{ p.year }}</span>{% if p.note %}<span class="gallery-note">{{ p.note }}</span>{% endif %}</figcaption>
</figure>
{%- endfor %}
</div>
{%- else -%}
<p class="bib-empty">nothing here yet.</p>
{%- endif %}
