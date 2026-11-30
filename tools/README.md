# Project pages

Each project card on the home page opens a page under `bewildered-office-891144.framer.app/work/<slug>/`.
Those pages are generated; do not edit them by hand.

## What is where

| File | What it is |
| --- | --- |
| `tools/projects.json` | One entry per project: slug, title, tagline, category, year, intro, PDF path. The order here is the order of the "Next project" links. |
| `tools/build_work.py` | `render` cuts each PDF board into image tiles; `pages` writes the HTML pages. |
| `tools/build_work_pages.py` | The page template. |
| `<site>/work/work.css` | The look of the project pages. |
| `<site>/work/<slug>/tiles.json` | The tiles of one board (written by `render`). |

Needs Python 3 with PyMuPDF (`fitz`) and Pillow.

## Rebuild

```bash
python3 tools/build_work.py render        # only boards that have no tiles yet
python3 tools/build_work.py render mysa --force   # re-cut one board after its PDF changed
python3 tools/build_work.py pages         # rewrite every page
```

## Add a project

1. Put the PDF in `<site>/pdfs/` (and in `portfolio-pdfs/`, which mirrors it).
2. Add an entry to `tools/projects.json`. Take the title, tagline and intro from the board itself.
3. Run `render` and `pages`.
4. Add the card on the home page, in the guardian script of `index.html`:
   - a row in `CARDS` (section 3) with the card's `group`: `uiux`, `graphic` or `other`. That is its
     entry in the category list under "PROJECTS" (`GROUPS`, section 4x);
   - a row in `EXTRA` (step 4b5) with its cover image in `<site>/images/` (`<name>.webp`, 1588px
     wide, 3:2, and `<name>-800.webp`). The six original cards come from the Framer export; every
     later card is cloned from the last of them.

## Notes

- A board whose PDF cannot be rendered can list `images` instead of `pdf` (see `navrasa`); it then
  gets no download link. The Navrasa PDF in this repo is damaged and needs a fresh export.
- Links inside the pages are root-relative (`/work/...`, `/pdfs/...`), so the site must be served
  from the domain root, as it is on Vercel.
