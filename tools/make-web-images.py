#!/usr/bin/env python3
"""Make light web copies of the big photos used on the case studies and Selected Work.

    python3 tools/make-web-images.py

Finds every image path in the page generators (case studies, Play pages, category pages). Any photo over 400 KB or wider than
2000px gets a copy in images/web/ (same folders, 2000px max, JPEG quality 80; PNGs with
transparency stay PNG). The page generators use the copy when there is one and fall back
to the original otherwise. Originals are never changed. Re-run after adding photos, then
re-run tools/build-case-studies.py, tools/build-play-pages.py and tools/build-category-pages.py.

Photos that iCloud has offloaded from this Mac are read from git instead.
"""
import io
import os
import re
import subprocess
from urllib.parse import unquote

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_SIDE, QUALITY, LIMIT = 2000, 80, 400 * 1024


def web_path(rel):
    """images/on call/x.JPG -> images/web/on call/x.jpg (or .png)"""
    base = re.sub(r"\.[^./]+$", "", rel[len("images/"):])
    return "images/web/" + base


def read(rel):
    path = os.path.join(ROOT, rel)
    try:
        with open(path, "rb") as f:
            data = f.read()
        if data:
            return data
    except OSError:
        pass
    # offloaded by iCloud ("dataless"): use the committed copy
    return subprocess.run(["git", "-C", ROOT, "cat-file", "-p", f"HEAD:{rel}"], capture_output=True).stdout


def main():
    src = "".join(open(os.path.join(ROOT, "tools", f)).read()
                  for f in ("build-case-studies.py", "build-play-pages.py", "build-category-pages.py"))
    rels = sorted({unquote(m) for m in re.findall(r'"(images/[^"]+?\.(?:jpe?g|png|webp))"', src, re.I)})
    made = skipped = 0
    total_before = total_after = 0
    for rel in rels:
        if rel.startswith("images/web/"):
            continue
        data = read(rel)
        if not data:
            print("  could not read", rel)
            continue
        im = Image.open(io.BytesIO(data))
        if getattr(im, "is_animated", False):   # animated WebP/GIF: a copy would freeze it on one frame
            skipped += 1
            continue
        if len(data) <= LIMIT and max(im.size) <= MAX_SIDE:
            skipped += 1
            continue
        im = ImageOps.exif_transpose(im)
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        has_alpha = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 255
        out = web_path(rel) + (".png" if has_alpha else ".jpg")
        os.makedirs(os.path.dirname(os.path.join(ROOT, out)), exist_ok=True)
        if has_alpha:
            im.save(os.path.join(ROOT, out), optimize=True)
        else:
            im.convert("RGB").save(os.path.join(ROOT, out), quality=QUALITY, optimize=True, progressive=True)
        after = os.path.getsize(os.path.join(ROOT, out))
        total_before += len(data); total_after += after; made += 1
        print(f"  {rel}: {len(data) // 1024} KB -> {after // 1024} KB")
    print(f"{made} web copies ({total_before // 1024} KB -> {total_after // 1024} KB), {skipped} already small")


if __name__ == "__main__":
    main()
