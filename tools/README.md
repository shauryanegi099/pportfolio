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
4. Add the card on the home page: in `index.html`, add a row to `CARDS` in the guardian script
   (section 3). The six original cards come from the Framer export; a new card has to be cloned
   the way the Caricature card is (section 4b5), with its own cover image in `<site>/images/`.

## Notes

- A board whose PDF cannot be rendered can list `images` instead of `pdf` (see `navrasa`); it then
  gets no download link. The Navrasa PDF in this repo is damaged and needs a fresh export.
- Links inside the pages are root-relative (`/work/...`, `/pdfs/...`), so the site must be served
  from the domain root, as it is on Vercel.
