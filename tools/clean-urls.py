#!/usr/bin/env python3
"""Drop ".html" from the site's internal links, so pages read as /nyt instead of /nyt.html.

GitHub Pages serves nyt.html at /nyt, and tools/serve.py does the same locally. Every build script runs this
at the end, and it's safe to run again by hand after editing a page (it only touches links still ending in .html).

  nyt.html             -> nyt
  index.html#contact   -> ./#contact
  ../index.html        -> ../
  thought.html         -> kept: the thought/ folder would win at /thought

External links (https://..., //...) are never touched.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {"thought"}          # a folder of the same name exists, so /thought would open the folder

LINK = re.compile(r'(?<=["\'(=])((?:\.\./)?(?:[A-Za-z0-9_%-]+/)*)([A-Za-z0-9_%-]+)\.html(?=[#?"\')\s])')


def fix(m):
    prefix, name = m.group(1), m.group(2)
    if name == "index":
        return prefix or "./"
    if name in KEEP and prefix in ("", "../"):
        return m.group(0)
    return prefix + name


def clean_text(s):
    return LINK.sub(fix, s)


def main(quiet=False):
    files = glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "thought", "*.html")) + \
        glob.glob(os.path.join(ROOT, "*.js"))
    changed = 0
    for f in sorted(files):
        s = open(f, encoding="utf-8").read()
        t = clean_text(s)
        if t != s:
            open(f, "w", encoding="utf-8").write(t)
            changed += 1
    if not quiet or changed:
        print(f"clean-urls: updated links in {changed} file(s)")


if __name__ == "__main__":
    main()
