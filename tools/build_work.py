#!/usr/bin/env python3
"""Build the project pages under <site>/work/ from the PDF boards.

    python3 tools/build_work.py render [--force] [slug ...]   # PDF board -> WebP tiles
    python3 tools/build_work.py pages                         # tiles + projects.json -> HTML pages

Projects are listed in tools/projects.json. Needs PyMuPDF (fitz) and Pillow.
Each board is one tall PDF page. It is cut into tiles at quiet rows (flat colour) so no cut
lands inside a picture or a line of text, and the tiles stack back into the board on the page.
"""
import html, io, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "bewildered-office-891144.framer.app")
CONF = os.path.join(ROOT, "tools", "projects.json")
TILE_H = 1800          # target tile height in output pixels
SEARCH = 320           # how far from the target a cut may move to find a quiet row
QUALITY = 82


def load():
    return json.load(io.open(CONF, encoding="utf-8"))


def quiet_cuts(page, out_w, out_h):
    """Cut rows (output pixels). Each is the flattest row near a multiple of TILE_H."""
    import fitz
    if out_h <= TILE_H * 1.35:
        return [0, out_h]
    lw = 240
    z = lw / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False, colorspace=fitz.csGRAY)
    lh, buf = pix.height, pix.samples
    def busy(r):                      # spread of grey values along one low-res row
        row = buf[r * pix.stride: r * pix.stride + pix.width]
        return max(row) - min(row)
    cuts, y = [0], 0
    while out_h - y > TILE_H * 1.35:
        target = y + TILE_H
        lo, hi = max(y + TILE_H // 2, target - SEARCH), min(out_h - TILE_H // 3, target + SEARCH)
        best, best_score = target, None
        for py in range(lo, hi, 4):
            r = min(lh - 1, max(0, int(py * lh / out_h)))
            score = (busy(r) + busy(max(0, r - 1)) + busy(min(lh - 1, r + 1)), abs(py - target))
            if best_score is None or score < best_score:
                best, best_score = py, score
        cuts.append(best)
        y = best
    cuts.append(out_h)
    return cuts


def render(p, force=False):
    import fitz
    from PIL import Image
    out_dir = os.path.join(SITE, "work", p["slug"])
    os.makedirs(out_dir, exist_ok=True)
    man_path = os.path.join(out_dir, "tiles.json")
    if os.path.exists(man_path) and not force:
        return p["slug"], json.load(open(man_path)), "kept"
    for f in os.listdir(out_dir):
        if f.endswith(".webp"):
            os.remove(os.path.join(out_dir, f))
    doc = fitz.open(os.path.join(SITE, p["pdf"]))
    tiles = []
    for page in doc:
        out_w = int(p.get("tile_width", 2000))
        z = out_w / page.rect.width
        out_h = int(round(page.rect.height * z))
        cuts = quiet_cuts(page, out_w, out_h)
        for a, b in zip(cuts, cuts[1:]):
            clip = fitz.Rect(page.rect.x0, page.rect.y0 + a / z, page.rect.x1, page.rect.y0 + b / z)
            pix = page.get_pixmap(matrix=fitz.Matrix(z, z), clip=clip, alpha=False)
            im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            if im.size != (out_w, b - a):                 # rounding can add or drop one pixel
                im = im.resize((out_w, b - a), Image.LANCZOS)
            name = "%02d.webp" % (len(tiles) + 1)
            im.save(os.path.join(out_dir, name), "WEBP", quality=QUALITY, method=4)
            tiles.append({"file": name, "w": out_w, "h": b - a,
                          "bytes": os.path.getsize(os.path.join(out_dir, name))})
    json.dump(tiles, open(man_path, "w"), indent=1)
    return p["slug"], tiles, "rendered"


def _render(args):
    return render(*args)


def cmd_render(argv):
    force = "--force" in argv
    want = [a for a in argv if not a.startswith("--")]
    projects = [p for p in load() if p.get("pdf") and (not want or p["slug"] in want)]   # no PDF, no tiles
    if not projects:
        sys.exit("No project to render: %s is not a slug with a PDF in tools/projects.json" % (", ".join(want) or "(none)"))
    with ProcessPoolExecutor(max_workers=min(7, len(projects))) as ex:
        for slug, tiles, how in ex.map(_render, [(p, force) for p in projects]):
            total = sum(t["bytes"] for t in tiles)
            print("%-20s %-8s %2d tiles  %5.2f MB  %s" % (slug, how, len(tiles), total / 1e6,
                  " ".join("%dx%d" % (t["w"], t["h"]) for t in tiles[:3]) + (" ..." if len(tiles) > 3 else "")))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "render":
        cmd_render(sys.argv[2:])
    elif cmd == "pages":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from build_work_pages import cmd_pages   # next to this file
        cmd_pages(load(), SITE)
    else:
        sys.exit(__doc__)
