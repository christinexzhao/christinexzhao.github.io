#!/usr/bin/env python3
"""Build one page per Play item (film.html, pottery.html, scrapbooking.html, print-publications.html,
miscellaneous.html). The content was moved here from the old accordion page, play-gallery.html.

    python3 tools/build-play-pages.py
    python3 tools/build-category-pages.py   # the Play grid reads names, tags and intros from here

Big photos load their light copies from images/web/ (run tools/make-web-images.py after adding photos).
"""
import html
import importlib.util
import os
import re
from urllib.parse import quote, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("cs", os.path.join(ROOT, "tools", "build-case-studies.py"))
cs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(cs)


def src(path):
    """web copy when there is one, URL-encoded either way"""
    s = cs.web_src(path)
    return s if s != path else quote(unquote(path))


def ig(handle):
    return f'<a href="https://www.instagram.com/{handle}" target="_blank" rel="noopener">@{handle}</a>'


# Each item: id, page, name, tag (shown on the Play grid), intro (HTML), card img for the Play grid,
# and blocks: ("gallery", [paths]), ("book", [spread paths]), ("embed", url, title),
# ("video", path, poster, label), ("sub", label, [paragraphs], [blocks]).
PLAY = [
    dict(id="film", page="film.html", name="Film Photography", tag="Hobby since high school",
         img="images/film/film%20photography.webp",
         intro=f"a hobby since high school. follow {ig('onebigfatdump')} for more.",
         blocks=[("gallery", [
             "images/film/film photography.webp", "images/film/picnic.webp", "images/film/IMG_7548.PNG.png",
             "images/film/Hawaii4.jpg", "images/film/R1-06921-0017.JPG.jpg", "images/film/R1-06922-0021.jpg",
             "images/film/Hawaii3.jpg", "images/film/R1-01527-0020.JPG.jpg", "images/film/R1-06922-0011.JPG.jpg",
             "images/film/R1-01525-0008.jpg", "images/film/000002810030.jpg.png", "images/film/IMG_7549.PNG.png",
             "images/film/IMG_7547.PNG.png", "images/film/000077760001.JPG.jpg", "images/film/000002780017.jpg",
             "images/film/Hawaii8.jpg", "images/film/000013610021.jpg"])]),
    dict(id="pottery", page="pottery.html", name="Pottery", tag="Ceramics",
         img="images/pottery/IMG_2487.jpg",
         intro=f"something about being an earth sign... i've loved ceramics since as long as i can remember. "
               f"follow {ig('onebigfatlump')} for more.",
         blocks=[("gallery", ["images/pottery/IMG_2487.jpg", "images/pottery/IMG_5323.jpg",
                              "images/pottery/IMG_5482.jpg", "images/pottery/IMG_6829.jpg",
                              "images/pottery/IMG_8275.jpg"])]),
    dict(id="scrapbooking", page="scrapbooking.html", name="Scrapbooking", tag="Junk journals",
         img="images/scrapbook/sb1.png",
         intro="“you want that for your junk journal?” the most common thing i hear while traveling, "
               "circa 2022. and the answer is always yes.",
         blocks=[("book", ["images/scrapbook/sb1.png", "images/scrapbook/sb2.png", "images/scrapbook/sb3.png",
                           "images/scrapbook/sb4.png", "images/scrapbook/sb5.png", "images/scrapbook/sb6.png",
                           "images/scrapbook/sb7.png", "images/scrapbook/sb8.png", "images/scrapbook/sb9.png",
                           "images/scrapbook/sb10.png", "images/scrapbook/sb11.png"])]),
    dict(id="print-publications", page="print-publications.html", name="Print Publications",
         tag="Tidal · Unravel Travel · Corona Chronicles", img=None,
         media_text="Tidal · Unravel Travel · Corona Chronicles",
         intro=None,
         blocks=[
             ("sub", "Tidal", ["tidal is nueva school's annual yearbook publication.",
                               "roles: editor-in-chief (2022), managing editor (2021)."],
              [("embed", "https://e.issuu.com/embed.html?d=2022_tidal_yearbook_-_for_the_record&u=thenuevaschool",
                "Tidal 2022 yearbook")]),
             ("sub", "Unravel Travel", ["nueva school's first and only travel magazine, an imprint of tidal.",
                                        "role: editor-in-chief (2022)."],
              [("embed", "https://e.issuu.com/embed.html?d=travel_mag_2022_no_last_names&u=thenuevaschool",
                "Unravel Travel 2022 magazine")]),
             ("sub", "Corona Chronicles", ["a passion project started during quarantine, aiming to document the big "
                                           "and small moments during the pandemic."],
              [("embed", "https://e.issuu.com/embed.html?d=quest_magazine_2020-21&u=christinexzhao",
                "Corona Chronicles magazine")]),
         ]),
    dict(id="miscellaneous", page="miscellaneous.html", name="Miscellaneous", tag="Automata · Stanford Photobooth",
         img="images/d.%20school/IMG_7732.jpg",
         intro="miscellaneous work through classes or personal projects.",
         blocks=[
             ("sub", "Design 11: Automata", ["a fully hand-crafted, self-run texas-themed automata machine constructed "
                                             "with colored paper and foam boards."],
              [("gallery", ["images/d. school/IMG_7732.jpg", "images/d. school/IMG_7772.jpg",
                            "images/d. school/IMG_7776 2.jpg", "images/d. school/IMG_7778 2.jpg"]),
               ("video", "images/web/d. school/IMG_7770.mp4", "images/web/d. school/IMG_7770-poster.jpg",
                "The automata machine running")]),
             ("sub", "GSE Makery: Stanford Photobooth", ["helped with UI/UX and photo strip designs for a "
                                                         "student-initiated photobooth on campus, built completely "
                                                         "from scratch."],
              [("gallery", ["images/d. school/photobooth 1.JPG", "images/d. school/photobooth 2.JPG",
                            "images/d. school/photobooth 3.JPG"])]),
         ]),
]

e = html.escape


def plain(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h))


def desc(item):
    """one line for the Play grid tile and the page description: the intro, or the first paragraph"""
    if item["intro"]:
        return plain(item["intro"])
    return plain(next(b[2][0] for b in item["blocks"] if b[0] == "sub"))


def block(b, item, counter):
    kind = b[0]
    if kind == "gallery":
        out = []
        for p in b[1]:
            counter[0] += 1
            out.append(f'<img src="{src(p)}" alt="{e(item["name"])}, photo {counter[0]}" loading="lazy">')
        return f'<div class="pl-gallery">{"".join(out)}</div>'
    if kind == "video":
        _, path, poster, label = b
        return (f'<video class="pl-video" src="{quote(path)}" poster="{quote(poster)}" controls muted playsinline '
                f'preload="none" aria-label="{e(label)}"></video>')
    if kind == "embed":
        return (f'<iframe class="pl-embed" src="{e(b[1])}" title="{e(b[2])}" loading="lazy" allowfullscreen></iframe>')
    if kind == "book":
        spreads = ",".join(f'"{src(p)}"' for p in b[1])
        return f'''<div class="pl-book-wrap" data-spreads='[{spreads}]'>
        <div class="pl-book" role="img" aria-label="Scrapbook spread">
          <div class="pl-book-left"></div><div class="pl-book-right"></div>
          <div class="pl-turner"><div class="pl-turner-front"></div><div class="pl-turner-back"></div></div>
        </div>
        <div class="pl-book-controls">
          <button class="pl-book-btn" data-dir="-1" aria-label="Previous spread">‹</button>
          <span class="pl-book-num" aria-live="polite"></span>
          <button class="pl-book-btn" data-dir="1" aria-label="Next spread">›</button>
        </div>
      </div>'''
    if kind == "sub":
        _, label, paras, inner = b
        return (f'<div class="pl-sub"><h2>{e(label)}</h2>' + "".join(f"<p>{p}</p>" for p in paras)
                + "".join(block(x, item, counter) for x in inner) + "</div>")
    raise ValueError(kind)


CSS = """
    body { margin: 0; background: #FAFAF8; display: flex; flex-direction: column; min-height: 100vh; }
    body > .site-footer { margin-top: auto; }
    @view-transition { navigation: auto; }
    .cs { --cs-accent: #2F7A00; }   /* Play green, darkened so hover text stays readable */
    .pl-hero { padding-bottom: 0; }
    .pl-hero .cs-lede a { text-decoration: underline; text-underline-offset: 0.15em; }
    .pl-hero .cs-lede a:hover { color: var(--cs-accent); }
    .pl-main { max-width: calc(var(--cs-wide) + 2 * var(--cs-gutter)); margin: clamp(40px, 5vw, 72px) auto 0;
               padding: 0 var(--cs-gutter); }
    .pl-gallery { columns: 3 280px; column-gap: 12px; margin-top: 24px; }
    .pl-gallery img { width: 100%; height: auto; margin: 0 0 12px; break-inside: avoid; background: #EDEDEA; }
    .pl-video { display: block; width: min(100%, 720px); margin-top: 12px; background: #EDEDEA; }
    .pl-sub + .pl-sub { margin-top: clamp(64px, 8vw, 112px); }
    .pl-sub h2 { font-size: clamp(22px, 2.2vw, 32px); font-weight: 700; letter-spacing: -0.03em; line-height: 1.1; }
    .pl-sub p { margin: 10px 0 0; max-width: 640px; font-family: 'Inter', system-ui, sans-serif; font-size: 16px;
                line-height: 1.6; color: #333; }
    .pl-embed { display: block; width: min(100%, 900px); aspect-ratio: 4 / 3; border: 0; margin-top: 24px; }

    /* scrapbook: a two-page spread that turns like a book */
    .pl-book-wrap { display: flex; flex-direction: column; align-items: center; gap: 16px; margin-top: 8px; }
    .pl-book { position: relative; display: flex; width: min(100%, 1100px); aspect-ratio: 1368 / 952;
               perspective: 2200px; box-shadow: 0 10px 48px rgba(0, 0, 0, 0.13); transform-style: preserve-3d; }
    .pl-book-left, .pl-book-right { width: 50%; height: 100%; background: #f5f0e6; overflow: hidden; }
    .pl-book-left { box-shadow: inset -5px 0 10px rgba(0, 0, 0, 0.07); }
    .pl-book::after { content: ''; position: absolute; left: calc(50% - 1px); top: 0; width: 2px; height: 100%;
                      background: linear-gradient(to right, rgba(0,0,0,0.1), rgba(0,0,0,0.02)); pointer-events: none; z-index: 20; }
    .pl-turner { position: absolute; top: 0; width: 50%; height: 100%; transform-style: preserve-3d; z-index: 15; }
    .pl-turner-front, .pl-turner-back { position: absolute; inset: 0; backface-visibility: hidden; background: #f5f0e6; overflow: hidden; }
    .pl-turner-back { transform: rotateY(180deg); }
    .pl-half { width: 100%; height: 100%; background-size: 200% 100%; background-repeat: no-repeat; }
    .pl-half.l { background-position: 0% center; }
    .pl-half.r { background-position: 100% center; }
    .pl-book-controls { display: flex; align-items: center; gap: 14px; }
    .pl-book-btn { width: 36px; height: 36px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.25); background: none;
                   font-size: 18px; line-height: 1; cursor: pointer; color: inherit; }
    .pl-book-btn:hover:not([disabled]) { border-color: var(--cs-ink); }
    .pl-book-btn:focus-visible { outline: 2px solid var(--cs-accent); outline-offset: 3px; }
    .pl-book-btn[disabled] { opacity: 0.25; cursor: default; }
    .pl-book-num { font-size: 12px; letter-spacing: 0.1em; color: var(--cs-muted); min-width: 4em; text-align: center; }
"""

BOOK_JS = """
  <script>
    /* scrapbook: turn the page; people who prefer reduced motion get an instant swap */
    document.querySelectorAll(".pl-book-wrap").forEach((wrap) => {
      const imgs = JSON.parse(wrap.dataset.spreads);
      const $ = (s) => wrap.querySelector(s);
      const left = $(".pl-book-left"), right = $(".pl-book-right"), turner = $(".pl-turner");
      const front = $(".pl-turner-front"), back = $(".pl-turner-back"), num = $(".pl-book-num");
      const [prevBtn, nextBtn] = wrap.querySelectorAll(".pl-book-btn");
      const half = (i, side) => `<div class="pl-half ${side}" style="background-image:url('${imgs[i]}')"></div>`;
      const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
      const MS = reduce ? 0 : 730;
      let cur = 0, busy = false;
      const rest = "left:50%;transform-origin:left center;transform:rotateY(0deg);transition:none;";
      function show() {
        left.innerHTML = half(cur, "l"); front.innerHTML = half(cur, "r"); right.innerHTML = ""; back.innerHTML = "";
        turner.style.cssText = rest;
        prevBtn.disabled = cur <= 0; nextBtn.disabled = cur >= imgs.length - 1;
        num.textContent = `${cur + 1} / ${imgs.length}`;
        busy = false;
      }
      function turn(dir) {
        const to = cur + dir;
        if (busy || to < 0 || to >= imgs.length) return;
        busy = true;
        if (dir > 0) {
          turner.style.cssText = rest;
          front.innerHTML = half(cur, "r"); back.innerHTML = half(to, "l"); right.innerHTML = half(to, "r");
        } else {
          turner.style.cssText = "left:0;transform-origin:right center;transform:rotateY(0deg);transition:none;";
          front.innerHTML = half(cur, "l"); back.innerHTML = half(to, "r"); left.innerHTML = half(to, "l");
          right.innerHTML = half(cur, "r");
        }
        turner.getBoundingClientRect();
        if (MS) {
          turner.style.transition = "transform 0.72s cubic-bezier(0.645,0.045,0.355,1)";
          turner.style.transform = `rotateY(${dir > 0 ? -180 : 180}deg)`;
        }
        setTimeout(() => { cur = to; show(); }, MS);
      }
      prevBtn.addEventListener("click", () => turn(-1));
      nextBtn.addEventListener("click", () => turn(1));
      wrap.addEventListener("keydown", (ev) => {
        if (ev.key === "ArrowLeft") turn(-1);
        if (ev.key === "ArrowRight") turn(1);
      });
      imgs.forEach((u) => { const i = new Image(); i.src = u; });   // warm the cache so turns don't flash
      show();
    });
  </script>"""


def render(item):
    i = PLAY.index(item)
    prv, nxt = PLAY[i - 1], PLAY[(i + 1) % len(PLAY)]
    counter = [0]
    body = "".join(block(b, item, counter) for b in item["blocks"])

    def link(p, label, cls):
        return (f'<a class="{cls}" href="{p["page"]}"><span class="cs-next-label">{label}</span>'
                f'<span class="cs-next-name">{e(p["name"])}</span><span class="cs-next-sub">{e(p["tag"])}</span></a>')

    footer = re.search(r'<footer class="site-footer">.*?</footer>', open(os.path.join(ROOT, "work.html")).read(), re.S).group(0)
    book_js = BOOK_JS if any(b[0] == "book" for b in item["blocks"]) else ""
    lede = f'\n      <p class="cs-lede">{item["intro"]}</p>' if item["intro"] else ""
    return f"""<!DOCTYPE html>
<!-- generated by tools/build-play-pages.py — edit the content there, then re-run it -->
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Christine Z — {e(item["name"])}</title>
  <meta name="description" content="{e(desc(item))}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,300..700;1,14..32,300..700&family=Host+Grotesk:ital,wght@0,300..800;1,300..800&family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png?v={cs.V}">
  <link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png?v={cs.V}">
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v={cs.V}">
  <link rel="icon" type="image/svg+xml" href="favicon.svg?v={cs.V}">
  <link rel="stylesheet" href="theme.css">
  <link rel="stylesheet" href="case-study.css">
  <style>{CSS}  </style>
</head>
<body data-page="play">
  <nav class="top-nav" aria-label="main">
    <a data-cat="work" href="selected-work.html">Work</a>
    <a data-cat="projects" href="projects.html">Projects</a>
    <a data-cat="thought" href="thought.html">Thought</a>
    <a data-cat="play" href="play.html" class="active" aria-current="page">Play</a>
  </nav>
  <a class="corner-link" href="index.html">Home</a>

  <main class="cs" data-cat="play">
    <header class="cs-hero pl-hero">
      <p class="cs-name">Play</p>
      <h1 class="cs-title">{e(item["name"])}</h1>{lede}
    </header>
    <div class="pl-main">
      {body}
    </div>
    <nav class="cs-next" aria-label="More play">
      <div class="cs-next-pair">{link(prv, "← Previous", "cs-prev-link")}{link(nxt, "Next →", "cs-next-link")}</div>
      <a class="cs-back" href="play.html" style="border:0;padding:0">← All Play</a>
    </nav>
  </main>

  {footer}{book_js}
  <script src="corner-link.js"></script>
  <script src="footer.js"></script>
</body>
</html>
"""


if __name__ == "__main__":
    for item in PLAY:
        open(os.path.join(ROOT, item["page"]), "w").write(render(item))
        print(f"wrote {item['page']}")
    import runpy; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean-urls.py"), run_name="__main__")   # drop .html from links
