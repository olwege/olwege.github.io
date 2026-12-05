---
layout: default
title: oliver wege
---
{%- assign bib = site.data.bibliography -%}

hi, i'm oliver – phd student in computational engineering at the chair for [computational analysis of technical systems](https://www.cats.rwth-aachen.de), rwth aachen university. you can find me on [the university webpage](https://www.cats.rwth-aachen.de/cms/cats/der-lehrstuhl/team/~bkckdt/wege-oliver/?lidx=1&allou=1) and on [orcid.org/0009-0003-9177-4131](https://orcid.org/0009-0003-9177-4131). emails are always welcome at [wege@cats.rwth-aachen.de](mailto:wege@cats.rwth-aachen.de) :)

[cv](#cv) · [publications](#publications) · [presentations](#presentations) · [theses](#theses) · [photos](/photos/) · [everything as pdf](/files/docs/wege_publications.pdf)
{: .toc}

# .curriculum vitae {#cv}
my cv is available as [pdf](/files/docs/wege_cv.pdf).

# .publications {#publications}
{% if bib.journal_articles.size > 0 %}
## .journal articles {#journal-articles}
{% include bibliography.html items=bib.journal_articles %}
{% endif %}
{% if bib.conference_proceedings.size > 0 %}
## .conference proceedings {#conference-proceedings}
{% include bibliography.html items=bib.conference_proceedings %}
{% endif %}

# .presentations {#presentations}
{% include bibliography.html items=bib.presentations %}

# .theses {#theses}
{% include bibliography.html items=bib.theses hide_authors="true" %}
