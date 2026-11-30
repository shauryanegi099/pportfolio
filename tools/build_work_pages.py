"""Writes <site>/work/<slug>/index.html for every project in tools/projects.json.

Run through build_work.py:   python3 tools/build_work.py pages
The look lives in <site>/work/work.css. Links are root-relative, so the site must sit at the domain root.
"""
import html, io, json, os
from urllib.parse import quote

ICONS = ('<link href="https://framerusercontent.com/images/f0EhgXWunWZsCvCzDGy44b0jj6Y.png" rel="icon" media="(prefers-color-scheme: light)">\n'
         '<link href="https://framerusercontent.com/images/4J6CXGUmoEtVlMcjzkR0rQZdo.png" rel="icon" media="(prefers-color-scheme: dark)">')
EMAIL = "preksha@prekshabaidportfolio.com"
GMAIL = "prekshabaid001@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/prekshabaid001"
E = html.escape


def size_label(n):
    mb = round(n / 1e6, 1)
    return ("%.0f MB" % mb) if mb >= 10 else ("%.1f MB" % mb)


def page(p, nxt, site):
    slug, title = p["slug"], p["title"]
    tagline, intro = p.get("tagline", ""), p.get("intro", "")
    # "context" (a competition, a course) already names the kind of work and the year
    meta_bits = [p["context"]] if p.get("context") else [p["category"], p["year"]]
    lead = tagline.strip()
    if lead and intro and lead[-1] not in ".!?":
        lead += "."
    desc = " ".join(x for x in (lead, intro.strip()) if x)
    if len(desc) > 200:
        desc = desc[:197].rsplit(" ", 1)[0] + "…"

    maxw = p.get("maxw", 1400)
    figs = []
    if p.get("images"):
        for i, im in enumerate(p["images"]):
            src = im["src"]
            srcset = "%s?scale-down-to=1024 1024w, %s 1598w" % (src, src) if "framerusercontent.com" in src else ""
            figs.append('<img src="%s"%s width="%d" height="%d" alt="%s"%s decoding="async">' % (
                E(src), (' srcset="%s" sizes="(max-width: %dpx) 100vw, %dpx"' % (E(srcset), maxw + 48, maxw)) if srcset else "",
                im["w"], im["h"], E(im["alt"]), "" if i == 0 else ' loading="lazy"'))
    else:
        tiles = json.load(open(os.path.join(site, "work", slug, "tiles.json")))
        n = len(tiles)
        for i, t in enumerate(tiles):
            alt = "%s project board" % title if n == 1 else "%s project board, part %d of %d" % (title, i + 1, n)
            figs.append('<img src="/work/%s/%s" width="%d" height="%d" alt="%s"%s decoding="async">' % (
                slug, t["file"], t["w"], t["h"], E(alt), "" if i < 2 else ' loading="lazy"'))

    download = ""
    if p.get("pdf"):
        nbytes = os.path.getsize(os.path.join(site, p["pdf"]))
        download = '<p class="dl"><a href="/%s" download>Download the PDF (%s)</a></p>' % (quote(p["pdf"]), size_label(nbytes))

    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Preksha Baid</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title} · Preksha Baid">
<meta property="og:description" content="{desc}">
{icons}
<link rel="preconnect" href="https://framerusercontent.com" crossorigin>
<link rel="stylesheet" href="/work/work.css">
</head>
<body>
<header class="bar">
  <a class="name" href="/">Preksha Baid</a>
  <nav aria-label="Main">
    <a href="/#work">Work</a>
    <a class="opt" href="/#about">About</a>
    <a href="/#contact">Contact</a>
    <a class="btn" href="/pdfs/resume.pdf" target="_blank" rel="noopener">Résumé</a>
  </nav>
</header>
<main>
  <div class="head">
    <p class="crumb"><a href="/#work">All projects</a></p>
    <h1>{title}</h1>
    {tagline}
    <p class="meta">{meta}</p>
    {intro}
    {download}
  </div>
  <div class="board" style="--maxw:{maxw}px">
    {figs}
  </div>
</main>
<a class="next" href="/work/{nslug}/">
  <span class="next-label">Next project</span>
  <span class="next-title">{ntitle}</span>
</a>
<footer class="foot">
  <p class="foot-links">
    <a href="mailto:{email}">{email}</a>
    <a href="mailto:{gmail}">{gmail}</a>
    <a href="{linkedin}" target="_blank" rel="noopener">LinkedIn</a>
    <a href="/pdfs/resume.pdf" target="_blank" rel="noopener">Résumé</a>
  </p>
  <p class="foot-copy">© 2026 Preksha Baid</p>
</footer>
</body>
</html>
""".format(
        title=E(title), desc=E(desc), icons=ICONS,
        tagline='<p class="tagline">%s</p>' % E(tagline) if tagline else "",
        meta=E(" · ".join(meta_bits)),
        intro='<p class="intro">%s</p>' % E(intro) if intro else "",
        download=download, maxw=maxw, figs="\n    ".join(figs),
        nslug=nxt["slug"], ntitle=E(nxt["title"]), email=EMAIL, gmail=GMAIL, linkedin=LINKEDIN)


def cmd_pages(projects, site):
    for i, p in enumerate(projects):
        out = os.path.join(site, "work", p["slug"])
        os.makedirs(out, exist_ok=True)
        io.open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page(p, projects[(i + 1) % len(projects)], site))
        print("wrote work/%s/index.html" % p["slug"])
