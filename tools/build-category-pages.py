#!/usr/bin/env python3
"""Build the four category pages (Selected Work, Projects, Thought, Play) from one template.

Every page has the same structure:
  * a full-color page (the category's color) with a big title,
  * one card per item, a rail on the left that tracks which card is on screen,
  * at the end, the four-category list is revealed underneath; one more scroll
    returns to the home page's list with that category filled in.

Edit the CONTENT below, then run from the site folder:
    python3 tools/build-category-pages.py
Text in [PLACEHOLDER ...] is waiting for real content.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# category key -> (page file, title, tag shown in the category list)
CATEGORIES = [
    ("work", "selected-work.html", "Selected Work", "product management"),
    ("projects", "projects.html", "Projects", "building products & brands"),
    ("thought", "thought.html", "Thought", "notes on products & design"),
    ("play", "play.html", "Play", "art & personal work"),
]

# Each card: id, name, tag (shown next to the name), desc, href (None = not clickable yet),
# img (None = image placeholder), soon (text shown on hover when there's no link yet).
# Thought uses a simple text list instead of cards (name, desc, href; no href = "Coming soon").
# Play uses a photo grid; each tile's grid position is named after its id (see .play-grid areas).
CONTENT = {
    # Selected Work: cards come from tools/build-case-studies.py (one source for names, subtitles, tags, metrics)
    "work": "from-case-studies",
    "projects": [
        dict(id="accord", name="Accord", tag="PM consensus tool · [PLACEHOLDER: year]", href=None, img=None,
             desc="Building consensus-reaching platform for PMs"),
        dict(id="vouch", name="Vouch (Log)", tag="Brand strategist · 2026", href="logapp.html",
             img="images/log/logmocknew.png",
             desc="Brand strategy for Log/Vouch. [PLACEHOLDER: one-line summary of the work and a result]"),
        dict(id="sourmilk", name="Sourmilk", tag="Growth & SEO/GEO · 2026", href="sourmilk.html",
             img="images/sourmilk/grocerystore.JPG",
             desc="Growth (SEO/GEO) for a yogurt brand"),
        dict(id="sonia", name="Sonia", tag="Growth · [PLACEHOLDER: year]", href=None, img=None,
             desc="Growth for an AI mental health startup. [PLACEHOLDER: one result]"),
        dict(id="iemote", name="iEmote", tag="[PLACEHOLDER: one-line summary]", href="iemote.html", img=None,
             desc="Building for social emotional learning"),
    ],
    "thought": [
        dict(id="apps", name="My Top 5 App Picks of 2026", tag="Essay", href="thought/top-5-app-picks-2026", img=None,
             desc="5 apps I've loved in the big 2026 and why.",
             meta="Dec 2026 · Essay · 10 min read",
             icons=["splid", "granola", "retro", "rodeo", "latent"]),   # images/thought/icon-*.png, for the home panel
        dict(id="ai-design", name="AI & Design", tag="Essay", href=None, img=None, soon="Coming soon",
             desc="Essay"),
        dict(id="spotify", name="Product Thinking: Spotify", tag="Teardown", href=None, img=None,
             soon="Coming soon", desc="Teardown"),
    ],
    # Play: cards come from tools/build-play-pages.py (each item has its own page)
    "play": "from-play-pages",
}

# Categories still being written: every item shows "Coming soon" with no link, placeholder text is hidden,
# and the category page is a plain list. Remove a key here when its pages are ready to go live.
COMING_SOON = {"projects"}


def clean(text):
    """drop [PLACEHOLDER: …] / [VERIFY: …] markers and any separator they leave dangling"""
    t = re.sub(r"\s*\[(PLACEHOLDER|VERIFY): [^\]]*\]", "", text or "")
    return re.sub(r"(\s*·\s*)+$", "", re.sub(r"^\s*·\s*", "", t)).strip()


def case_study_cards(category="work"):
    """Cards built from the case-study content so the two never disagree (Selected Work, plus Sync on Projects)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("cs", os.path.join(ROOT, "tools", "build-case-studies.py"))
    cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
    cards = []
    for i, p in enumerate(cs.PROJECTS):
        if p.get("category", "work") != category or p.get("hidden"):
            continue
        # soon=…: not linked yet, that text shows on hover. No card image yet: the name in large type instead.
        cards.append(dict(id=p["id"], name=p["name"], tag=p.get("subtitle") or p["title"],
                          href=None if p.get("soon") else p["page"], soon=p.get("soon"),
                          img=cs.web_src(p["card_img"]) if p.get("card_img") else None,
                          media_text=None if p.get("card_img") else p["name"], desc=None, disciplines=p["disciplines"],
                          phones=cs.phone_frames(p["card_phones"]) if p.get("card_phones") else None,
                          metrics=p.get("card_metrics", [])))
    return cards


# "Currently Building": cards for case studies with category="building" in tools/build-case-studies.py,
# in a section of its own right after the Selected Work cards (home page and selected-work.html).
# It takes the pink of BUILDING_COLOR's category (see the colors at the top of theme.css).
BUILDING_TITLE = "Currently Building"
BUILDING_COLOR = "projects"


def building_section():
    """the Currently Building section; empty when nothing is in that category"""
    cards = case_study_cards("building")
    if not cards:
        return ""
    e = html.escape
    rail = "".join(f'          <a class="rail-link" href="#case-{c["id"]}">{e(c["name"])}</a>\n' for c in cards)
    return (f'      <section class="building-section showcase" id="building" data-cat="{BUILDING_COLOR}" aria-label="{e(BUILDING_TITLE)}">\n'
            f'        <header class="showcase-head">\n'
            f'          <h2 class="showcase-title">{e(BUILDING_TITLE)}</h2>\n'
            f'        </header>\n'
            f'        <nav class="rail" aria-label="{e(BUILDING_TITLE)}">\n'
            f'          <div class="rail-list">\n{rail}'
            f'          <span class="rail-dot" aria-hidden="true"></span>\n'
            f'          </div>\n'
            f'        </nav>\n'
            + "".join(card(c) for c in cards)
            + '      </section>\n')


ARROW = ('<svg width="28" height="28" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M200,64V168a8,'
         '8,0,0,1-16,0V83.31L69.66,197.66a8,8,0,0,1-11.32-11.32L172.69,72H88a8,8,0,0,1,0-16H192A8,8,0,0,1,200,64Z"/></svg>')


def play_cards():
    """Play grid tiles, built from the Play pages so names, tags and intros never disagree."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("pl", os.path.join(ROOT, "tools", "build-play-pages.py"))
    pl = importlib.util.module_from_spec(spec); spec.loader.exec_module(pl)
    return [dict(id=p["id"], name=p["name"], tag=p["tag"], href=p["page"], img=p["img"],
                 media_text=p.get("media_text"), desc=pl.desc(p)) for p in pl.PLAY]


def footer_markup():
    s = open(os.path.join(ROOT, "work.html")).read()
    return re.search(r'<footer class="site-footer">.*?</footer>', s, re.S).group(0)


def cat_list():
    rows = ""
    for key, page, title, tag in CATEGORIES:
        rows += (f'        <a class="cat-item" data-cat="{key}" href="{page}">\n'
                 f'          <span class="cat-name">{html.escape(title)}</span>\n'
                 f'        </a>\n')
    return rows


def card(c):
    live = bool(c.get("href"))
    e = html.escape
    if c.get("phones"):
        media = c["phones"]
    elif c.get("img"):
        media = f'<img src="{c["img"]}" alt="{e(c["name"])}" loading="lazy">'
    elif c.get("media_text"):
        media = f'<span class="case-media-text">{e(c["media_text"])}</span>'
    else:
        media = '<span class="case-media-placeholder">[PLACEHOLDER: hero image]</span>'
    link = f'<a class="case-link" href="{c["href"]}" aria-label="Open {e(c["name"])}"></a>' if live else ""
    soon = "" if live else f'<span class="case-soon">{e(c.get("soon", "Case study coming soon"))}</span>'
    arrow = f'<span class="case-arrow">{ARROW}</span>' if live else ""
    desc = f'<p class="case-desc">{e(c["desc"])}</p>' if c.get("desc") else ""
    metrics = ('<dl class="case-metrics">' + "".join(f"<div><dt>{e(n)}</dt><dd>{e(l)}</dd></div>" for n, l in c["metrics"])
               + "</dl>") if c.get("metrics") else ""
    disc = (f'<p class="case-disc">{" · ".join(e(d) for d in c["disciplines"])}</p>') if c.get("disciplines") else ""
    return f'''
        <section class="case" id="case-{c["id"]}" aria-label="{e(c["name"])}">
          <article class="case-card {"is-live" if live else "is-soon"}{" is-featured" if c.get("featured") else ""}">
            <span class="case-bg" aria-hidden="true"></span>
            {link}
            <div class="case-head">
              <h3 class="case-title">{e(c["name"])}</h3>
              <span class="case-tagline"><span class="case-tag">{e(c["tag"])}</span>{soon}</span>
              {arrow}
            </div>
            <div class="case-media">{media}</div>
            {desc}{metrics}{disc}
          </article>
        </section>
'''


CSS = """
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    :root { --white:#FAFAF8; --ink:#1A1A1A; --grotesk:'Host Grotesk', system-ui, sans-serif; }
    body { background: var(--white); color: var(--ink); font-family: var(--grotesk); }
    /* the page's text color, fixed here so links with their own data-cat don't change it */
    body { --page-on: var(--on-cat); }
    @view-transition { navigation: auto; }

    /* on the colored page, the menu and name use the category's text color */
    .site-header { position: fixed; top: 0; right: 0; padding: 20px 32px; z-index: 300; }
    .site-header h1 { font-family: 'Host Grotesk', system-ui, sans-serif; font-size: 18px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }
    .page-wrapper .corner-link { color: var(--page-on); }
    .page-wrapper .top-nav a { color: var(--page-on); }
    .page-wrapper .top-nav a:hover, .page-wrapper .top-nav a:focus-visible { color: var(--page-on); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 6px; }
    .page-wrapper .top-nav a.active { text-decoration-color: var(--page-on); }
    .page-wrapper .top-nav a:focus-visible { outline-color: var(--page-on); }

    /* structure borrowed from the project pages: content scrolls over a fixed back panel */
    .page-wrapper { position: relative; z-index: 2; background: var(--cat); color: var(--on-cat); }
    .reveal-spacer { position: relative; z-index: 2; height: 100vh; height: 100svh; pointer-events: none; }
    html { overscroll-behavior-y: none; }   /* no rubber-band bounce past the top or bottom */
    .back-panel:not(.is-near) { visibility: hidden; }   /* only revealed at the end, never peeking through at the top */
    .back-panel { position: fixed; inset: 0; z-index: 1; display: flex; flex-direction: column; background: var(--white); color: var(--ink); }
    .back-main { flex: 1; display: flex; flex-direction: column; justify-content: center; padding: 96px clamp(24px, 7vw, 160px) 40px; }
    .back-label { font-size: 14px; letter-spacing: 0.06em; opacity: 0.7; }
    .back-hint { margin-top: 28px; font-size: 13px; letter-spacing: 0.04em; opacity: 0.7; }
    .back-panel .site-footer { position: relative; display: flex; align-items: center; justify-content: space-between; padding-left: 60px; padding-right: 60px; color: rgba(255,255,255,0.55); font-size: 12px; letter-spacing: 0.08em; }
    .back-panel .footer-icons a { color: rgba(255,255,255,0.55); display: flex; }

    /* ── showcase: title, one card per screen, rail on the left ── */
    .showcase { position: relative; font-family: var(--grotesk); }
    .showcase-head { min-height: 70vh; display: flex; align-items: flex-end; padding: 0 clamp(24px, 7vw, 160px) clamp(24px, 4vw, 48px); }
    .showcase-title { font-size: clamp(44px, 7vw, 120px); font-weight: 700; letter-spacing: -0.045em; line-height: 0.9; }

    .rail { position: fixed; top: 50%; left: clamp(20px, 2.6vw, 40px); z-index: 20; transform: translateY(-50%); opacity: 0; visibility: hidden; transition: opacity 0.3s ease, visibility 0s linear 0.3s; }
    .rail.is-on { opacity: 1; visibility: visible; transition: opacity 0.3s ease, visibility 0s; }
    .rail-list { position: relative; display: flex; flex-direction: column; gap: 10px; padding-left: 16px; }
    .rail-link { font-size: 14px; line-height: 1.25; max-width: 13em; color: color-mix(in srgb, var(--on-cat) 60%, transparent); text-decoration: none; transition: color 0.15s ease; }
    .rail-link:hover, .rail-link[aria-current="true"] { color: var(--on-cat); }
    .rail-link:focus-visible { outline: 2px solid var(--on-cat); outline-offset: 3px; }
    .rail-dot { position: absolute; left: 0; top: 0; width: 8px; height: 8px; border-radius: 50%; background: var(--on-cat); transition: transform 0.45s cubic-bezier(0.32, 0.72, 0, 1); }

    /* Currently Building: its own colored section after the Selected Work cards */
    .building-section { position: relative; background: var(--cat); color: var(--on-cat); text-transform: none; font-family: var(--grotesk); }
    .building-section .showcase-head { min-height: 0; padding-top: clamp(96px, 14vh, 160px); }

    .case { min-height: 100vh; min-height: 100svh; display: flex; align-items: center; justify-content: center; padding: 96px clamp(24px, 7vw, 160px); }
    .case-card { position: relative; width: 100%; max-width: 760px; display: flex; flex-direction: column; gap: 18px; }
    .case-bg { position: absolute; inset: -24px; border-radius: 14px; background: color-mix(in srgb, var(--on-cat) 12%, transparent); opacity: 0; transition: opacity 0.3s ease; }
    .case-card.is-live:hover .case-bg, .case-card.is-live:has(.case-link:focus-visible) .case-bg { opacity: 1; }
    .case-link { position: absolute; inset: -24px; z-index: 2; border-radius: 14px; }
    .case-link:focus-visible { outline: 2.5px solid var(--on-cat); outline-offset: 2px; }
    .case-head { position: relative; display: flex; align-items: baseline; flex-wrap: wrap; gap: 4px 20px; padding-right: 44px; }
    .case-title { font-size: clamp(22px, 2vw, 28px); font-weight: 700; letter-spacing: -0.02em; line-height: 1.15; }
    .case-tagline { position: relative; display: grid; font-size: clamp(15px, 1.2vw, 18px); opacity: 0.8; }
    .case-tag, .case-soon { grid-area: 1 / 1; transition: opacity 0.35s ease, filter 0.35s ease; }
    .case-soon { opacity: 0; filter: blur(6px); }
    .case-card.is-soon:hover .case-tag { opacity: 0; filter: blur(6px); }
    .case-card.is-soon:hover .case-soon { opacity: 1; filter: none; }
    .case-arrow { position: absolute; right: 0; top: -2px; opacity: 0; transform: translate(-4px, 4px); transition: opacity 0.3s ease, transform 0.4s cubic-bezier(0.16, 1, 0.3, 1); }
    .case-card.is-live:hover .case-arrow, .case-card.is-live:has(.case-link:focus-visible) .case-arrow { opacity: 1; transform: none; }
    .case-media { position: relative; aspect-ratio: 16 / 9; overflow: hidden; border-radius: 6px; background: color-mix(in srgb, var(--on-cat) 10%, transparent); }
    .case-media img { width: 100%; height: 100%; object-fit: cover; display: block; }
    /* app screens, already framed as iPhones (card_phones in tools/build-case-studies.py) */
    .case-media .phones { display: flex; align-items: center; justify-content: center; gap: 1%; height: 100%; padding: 4% 0 2%; }
    .case-media .phone { height: 100%; flex: none; }
    .case-media .phone img { display: block; width: auto; height: 100%; object-fit: contain; }
    .case-media-placeholder, .case-media-text { position: absolute; inset: 0; display: grid; place-items: center; text-align: center; padding: 24px; border-radius: 6px; }
    .case-media-placeholder { border: 1.5px dashed color-mix(in srgb, var(--on-cat) 45%, transparent); font-size: 15px; opacity: 0.85; }
    .case-media-text { font-size: clamp(24px, 3vw, 44px); font-weight: 700; letter-spacing: -0.03em; }
    .case-desc { position: relative; font-size: clamp(16px, 1.25vw, 19px); line-height: 1.5; max-width: 36em; opacity: 0.9; }

    .case-metrics { position: relative; display: flex; flex-wrap: wrap; gap: 14px 40px; }
    .case-metrics dt { font-size: clamp(28px, 3vw, 44px); font-weight: 700; letter-spacing: -0.04em; line-height: 1; }
    .case-metrics dd { margin: 6px 0 0; font-size: 14px; opacity: 0.85; }
    .case-disc { position: relative; font-size: 14px; letter-spacing: 0.02em; opacity: 0.75; }
    /* ── Thought: a simple text list (no photos, no rail) ── */
    .writing { min-height: 100vh; min-height: 100svh; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2.6fr); gap: 40px clamp(32px, 5vw, 96px); align-items: start; align-content: start; padding: clamp(120px, 14vh, 180px) clamp(24px, 7vw, 160px) 120px; }
    .writing-title { font-size: clamp(40px, 4.6vw, 76px); font-weight: 700; letter-spacing: -0.045em; line-height: 0.95; }
    .writing-list { list-style: none; border-top: 1px solid color-mix(in srgb, var(--on-cat) 28%, transparent); }
    .writing-row { position: relative; display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr) auto; align-items: center; gap: 12px clamp(20px, 3vw, 48px); padding: clamp(20px, 2.4vw, 30px) clamp(12px, 1.4vw, 20px); border-bottom: 1px solid color-mix(in srgb, var(--on-cat) 28%, transparent); color: inherit; text-decoration: none; transition: background-color 0.25s ease; }
    a.writing-row:hover, a.writing-row:focus-visible { background: color-mix(in srgb, var(--on-cat) 9%, transparent); }
    a.writing-row:focus-visible { outline: 2.5px solid var(--on-cat); outline-offset: 2px; }
    .writing-name { font-size: clamp(20px, 1.9vw, 28px); font-weight: 600; letter-spacing: -0.02em; line-height: 1.2; }
    .writing-desc { font-size: clamp(15px, 1.15vw, 17px); line-height: 1.5; opacity: 0.8; }
    .writing-end { font-size: 13px; letter-spacing: 0.04em; opacity: 0.75; white-space: nowrap; justify-self: end; }
    .writing-end svg { display: block; transition: transform 0.25s ease; }
    a.writing-row:hover .writing-end svg { transform: translateX(4px); }
    .writing-all { display: inline-block; margin-top: 40px; font-size: 14px; font-weight: 500; letter-spacing: 0.1em; text-transform: uppercase; color: inherit; text-decoration: none; border-bottom: 1.5px solid transparent; transition: border-color 0.2s ease; }
    .writing-all:hover, .writing-all:focus-visible { border-bottom-color: currentColor; }
    .writing-all:focus-visible { outline: 2.5px solid var(--on-cat); outline-offset: 4px; }
    @media (max-width: 900px) {
      .writing { grid-template-columns: 1fr; }
      .writing-row { grid-template-columns: 1fr auto; }
      .writing-desc { grid-column: 1 / -1; grid-row: 2; }
    }

    /* ── Play: photo grid; each tile opens that item's own page ── */
    .play { padding: clamp(120px, 14vh, 180px) clamp(24px, 7vw, 160px) 120px; }
    .play-title { font-size: clamp(44px, 7vw, 120px); font-weight: 700; letter-spacing: -0.045em; line-height: 0.9; margin-bottom: clamp(28px, 4vw, 56px); }
    .play-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      grid-auto-rows: clamp(200px, 22vw, 340px);
      gap: clamp(10px, 1.2vw, 18px);
      grid-template-areas:
        "film film pottery"
        "film film scrapbooking"
        "print-publications miscellaneous miscellaneous";
    }
    .tile { position: relative; overflow: hidden; border-radius: 8px; display: block; color: #fff; text-decoration: none; background: var(--ink); }
    .tile img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: transform 0.6s cubic-bezier(0.2, 0.7, 0.2, 1); }
    .tile:hover img, .tile:focus-visible img { transform: scale(1.05); }
    .tile::after { content: ''; position: absolute; inset: 0; background: linear-gradient(to top, rgba(0,0,0,0.6), rgba(0,0,0,0) 55%); pointer-events: none; }
    .tile-label { position: absolute; left: 0; right: 0; bottom: 0; z-index: 1; padding: clamp(14px, 1.6vw, 22px); display: flex; flex-direction: column; gap: 2px; }
    .tile-name { font-size: clamp(18px, 1.7vw, 26px); font-weight: 700; letter-spacing: -0.02em; line-height: 1.15; }
    .tile-tag { font-size: 14px; opacity: 0.85; }
    .tile-arrow { position: absolute; top: clamp(12px, 1.4vw, 18px); right: clamp(12px, 1.4vw, 18px); z-index: 1; opacity: 0; transform: translate(-4px, 4px); transition: opacity 0.3s ease, transform 0.4s cubic-bezier(0.16, 1, 0.3, 1); }
    .tile:hover .tile-arrow, .tile:focus-visible .tile-arrow { opacity: 1; transform: none; }
    .tile:focus-visible { outline: 3px solid var(--on-cat); outline-offset: 3px; }
    /* tile without a photo (Print Publications): type on black */
    .tile--text { color: var(--cat); }
    .tile--text::after { display: none; }
    .tile-text { position: absolute; inset: 0; display: grid; place-items: center; padding: 24px; text-align: center; font-size: clamp(20px, 2.2vw, 34px); font-weight: 700; letter-spacing: -0.03em; line-height: 1.1; transition: transform 0.6s cubic-bezier(0.2, 0.7, 0.2, 1); }
    .tile--text:hover .tile-text { transform: scale(1.04); }
    .tile-text-tag { display: block; margin-top: 10px; font-size: 14px; font-weight: 400; letter-spacing: 0; opacity: 0.9; }
    @media (max-width: 760px) {
      .play-grid { grid-template-columns: 1fr; grid-template-areas: none; grid-auto-rows: auto; }
      .play-grid .tile { grid-area: auto !important; aspect-ratio: 4 / 3; }
    }
    @media (prefers-reduced-motion: reduce) { .tile img, .tile-text, .tile-arrow { transition: none; } }

    @media (max-width: 900px) { .rail { display: none; } }
    @media (max-width: 760px) {
      .back-panel .site-footer { padding-left: 16px; padding-right: 16px; }
      .showcase-head { min-height: 50vh; padding: 0 24px 24px; }
      .case { padding: 72px 24px; min-height: auto; }
      .case-bg, .case-link { inset: -12px; }
    }
    @media (prefers-reduced-motion: reduce) {
      .rail, .rail-dot, .case-bg, .case-arrow, .case-tag, .case-soon { transition: none; }
    }
"""

SCRIPT = """
    /* side rail: shows while the cards are on screen; the dot follows the one nearest the middle
       (one rail per section: Selected Work, and Currently Building after it) */
    document.querySelectorAll(".showcase").forEach(function (showcase) {
      const rail = showcase.querySelector(".rail");
      if (!rail) return;   // Thought has no cards / rail
      const links = [...rail.querySelectorAll(".rail-link")];
      const dot = rail.querySelector(".rail-dot");
      const cases = [...showcase.querySelectorAll(".case")];
      let frame = 0, current = -1;
      function update() {
        frame = 0;
        const vh = window.innerHeight;
        const r = showcase.getBoundingClientRect();
        rail.classList.toggle("is-on", cases[0].getBoundingClientRect().top < vh * 0.6 && r.bottom > vh * 0.62);
        let best = 0, bestDist = Infinity;
        cases.forEach((c, i) => {
          const b = c.getBoundingClientRect();
          const d = Math.abs(b.top + b.height / 2 - vh / 2);
          if (d < bestDist) { bestDist = d; best = i; }
        });
        if (best !== current) {
          current = best;
          links.forEach((l, i) => l.setAttribute("aria-current", String(i === best)));
          const l = links[best];
          dot.style.transform = `translateY(${l.offsetTop + l.offsetHeight / 2 - 4}px)`;
        }
      }
      const queue = () => { if (!frame) frame = requestAnimationFrame(update); };
      window.addEventListener("scroll", queue, { passive: true });
      window.addEventListener("resize", queue);
      update();
    });

    /* back panel: hovering a category fills it with that color (same as the home page) */
    (function () {
      const panel = document.querySelector(".back-panel");
      // keep it hidden until the end of the page is near, so it can't flash during an overscroll at the top
      const near = () => panel.classList.toggle("is-near",
        window.scrollY + 2 * window.innerHeight >= document.documentElement.scrollHeight);
      window.addEventListener("scroll", near, { passive: true });
      window.addEventListener("resize", near);
      near();
      const home = panel.dataset.cat;
      panel.querySelectorAll(".cat-item").forEach((item) => {
        const on = () => { panel.dataset.cat = item.dataset.cat; panel.classList.add("is-hovering"); };
        const off = () => { panel.classList.remove("is-hovering"); panel.dataset.cat = home; };
        item.addEventListener("mouseenter", on);
        item.addEventListener("focus", on);
        item.addEventListener("mouseleave", off);
        item.addEventListener("blur", off);
      });
    })();

    /* at the very bottom, one more scroll returns to the home page's category list */
    (function () {
      const ORDER = ["work", "projects", "thought", "play"];   // continue to the next shelf on the home page
      const HOME = "index.html#" + (ORDER[ORDER.indexOf(document.body.dataset.page) + 1] || "contact");
      const atBottom = () => window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 10;
      let gone = false;
      const go = () => { if (!gone) { gone = true; window.location.href = HOME; } };
      window.addEventListener("wheel", (e) => { if (atBottom() && e.deltaY > 0) go(); }, { passive: true });
      let touchY = null;
      window.addEventListener("touchstart", (e) => { touchY = e.touches[0].clientY; }, { passive: true });
      window.addEventListener("touchend", (e) => {
        if (touchY !== null && atBottom() && touchY - e.changedTouches[0].clientY > 40) go();
        touchY = null;
      }, { passive: true });
      window.addEventListener("keydown", (e) => {
        if (atBottom() && ["ArrowDown", "PageDown", " ", "End"].includes(e.key)) go();
      });
    })();
"""


ARROW_RIGHT = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
               'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')


def writing_section(title, items, all_link=True):
    e = html.escape
    rows = ""
    for c in items:
        inner = (f'<span class="writing-name">{e(c["name"])}</span>'
                 f'<span class="writing-desc">{e(c["desc"])}</span>')
        if c.get("href"):
            rows += f'          <li><a class="writing-row" href="{c["href"]}">{inner}<span class="writing-end">{ARROW_RIGHT}</span></a></li>\n'
        else:
            rows += f'          <li><div class="writing-row">{inner}<span class="writing-end">{e(c.get("soon", "Coming soon"))}</span></div></li>\n'
    return f"""    <section class="writing showcase-plain">
      <h2 class="writing-title">{e(title)}</h2>
      <div>
        <ol class="writing-list">
{rows}        </ol>
{'        <a class="writing-all" href="thought/index.html">All writing →</a>' + chr(10) if all_link else ""}      </div>
    </section>
"""


def play_grid(title, items):
    e = html.escape
    tiles = ""
    for c in items:
        arrow = f'<span class="tile-arrow">{ARROW}</span>'
        label = (f'<span class="tile-label"><span class="tile-name">{e(c["name"])}</span>'
                 f'<span class="tile-tag">{e(c["tag"])}</span></span>')
        if c.get("img"):
            inner = f'<img src="{c["img"]}" alt="" loading="lazy">{label}{arrow}'
            cls = "tile"
        else:
            # no photo: the name in large type, the tagline underneath
            inner = (f'<span class="tile-text"><span>{e(c["name"])}'
                     f'<span class="tile-text-tag">{e(c["tag"])}</span></span></span>{arrow}')
            cls = "tile tile--text"
        tiles += (f'        <a class="{cls}" href="{c["href"]}" style="grid-area: {c["id"]}" '
                  f'aria-label="{e(c["name"])}: {e(c["desc"])}">{inner}</a>\n')
    return f"""    <section class="play">
      <h2 class="play-title">{e(title)}</h2>
      <div class="play-grid">
{tiles}      </div>
    </section>
"""


def cards_for(key):
    if CONTENT[key] == "from-case-studies":
        cards = case_study_cards()
    elif CONTENT[key] == "from-play-pages":
        cards = play_cards()
    else:
        cards = CONTENT[key]
    if key == "projects":
        cards = case_study_cards("projects") + cards   # case studies that live on Projects (Sync) come first
    cards = [dict(c, img=web_img(c["img"])) if c.get("img") else c for c in cards]
    if key in COMING_SOON:
        cards = [dict(c, href=None, soon="Coming soon", tag=clean(c.get("tag")),
                      desc=clean(c.get("desc")) or clean(c.get("tag"))) for c in cards]
    return cards


def web_img(src):
    """light copy from tools/make-web-images.py when there is one"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("cs", os.path.join(ROOT, "tools", "build-case-studies.py"))
    cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
    return cs.web_src(src)


def build(key, page, title):
    cards = cards_for(key)
    rail = "".join(f'          <a class="rail-link" href="#case-{c["id"]}">{html.escape(c["name"])}</a>\n' for c in cards)
    nav = "".join(
        f'      <a data-cat="{k}" href="{p}"{" class=\"active\" aria-current=\"page\"" if k == key else ""}>{t.split()[-1]}</a>\n'
        for k, p, t, _ in CATEGORIES)
    if key in COMING_SOON:
        main = writing_section(title, cards, all_link=False)
    elif key == "thought":
        main = writing_section(title, cards, all_link=False)   # the list here is already every piece
    elif key == "play":
        main = play_grid(title, cards)
    else:
        main = f"""    <div class="showcase" id="showcase">
      <header class="showcase-head">
        <h2 class="showcase-title">{html.escape(title)}</h2>
      </header>
      <nav class="rail" aria-label="{html.escape(title)}">
        <div class="rail-list">
{rail}          <span class="rail-dot" aria-hidden="true"></span>
        </div>
      </nav>
{"".join(card(c) for c in cards)}    </div>
{building_section() if key == "work" else ""}"""
    out = f"""<!DOCTYPE html>
<!-- generated by tools/build-category-pages.py — edit the content there, then re-run it -->
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Christine Z — {html.escape(title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,300..700;1,14..32,300..700&family=Host+Grotesk:ital,wght@0,300..800;1,300..800&family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png?v=5fade43f">
  <link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png?v=5fade43f">
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v=5fade43f">
  <link rel="icon" type="image/svg+xml" href="favicon.svg?v=5fade43f">
  <link rel="stylesheet" href="theme.css">
  <style>{CSS}  </style>
</head>
<body data-cat="{key}" data-page="{key}">

  <!-- revealed at the end of the page: the four categories, same as the home page list -->
  <div class="back-panel cat-panel" data-cat="{key}">
    <div class="back-main">
      <nav class="cat-list" aria-label="Explore my work">
{cat_list()}      </nav>
      <p class="back-hint">Keep scrolling to go back home ↓</p>
    </div>
    {footer_markup()}
  </div>

  <div class="page-wrapper">
    <nav class="top-nav" aria-label="main">
{nav}    </nav>
    <a class="corner-link" href="index.html">Home</a>

{main}  </div>
  <div class="reveal-spacer"></div>

  <script>{SCRIPT}  </script>
  <script src="corner-link.js"></script>
  <script src="footer.js"></script>
</body>
</html>
"""
    open(os.path.join(ROOT, page), "w").write(out)
    print(f"wrote {page} ({len(cards)} cards)")


# ── project pages: what's revealed at their end, and where one more scroll takes you ──
# page -> (category it belongs to, its card id on that category page)
PROJECT_PAGES = {
    "oncallcafe.html": ("work", "oncall"),
    "beliapp.html": ("work", "beli"),
    "logapp.html": ("projects", "vouch"),
    "sourmilk.html": ("projects", "sourmilk"),
}


def _element_span(s, start):
    """(start, end) of the <div> that opens at `start`, matching nested divs."""
    depth = 0
    for m in re.finditer(r"<div\b|</div>", s[start:]):
        depth += 1 if m.group(0) != "</div>" else -1
        if depth == 0:
            return start, start + m.end()
    raise ValueError("unbalanced div")


def patch_project_page(page, key, case_id):
    path = os.path.join(ROOT, page)
    s = open(path).read()
    cat_page, cat_title = next((p, t) for k, p, t, _ in CATEGORIES if k == key)

    # back panel takes the category's color and lists that category's items
    s = re.sub(r'<div class="back-panel"(?: data-cat="\w+")?>', f'<div class="back-panel" data-cat="{key}">', s, count=1)
    rows = ""
    for c in cards_for(key):
        href = c.get("href") or f"{cat_page}#case-{c['id']}"
        if c.get("href") == page:
            href = f"{cat_page}#case-{c['id']}"
        current = " is-current" if c["id"] == case_id else ""
        rows += (f'                <a href="{href}" class="bp-item{current}">\n'
                 f'                    <span class="bp-name">{html.escape(c["name"])}</span>\n'
                 f'                    <div class="bp-tags"><span class="bp-tag">{html.escape(c["tag"])}</span></div>\n'
                 f'                </a>\n')
    i = s.index('<div class="bp-list">')
    a, b = _element_span(s, i)
    s = s[:a] + '<div class="bp-list">\n' + rows + '            </div>' + s[b:]
    label = f'<p class="bp-label">{html.escape(cat_title)}</p>'
    s = re.sub(r'<p class="bp-label">[^<]*</p>\s*', "", s)
    s = s.replace('<div class="bp-list">', label + '\n            <div class="bp-list">', 1)

    # one more scroll at the bottom → that category page, at this project's card
    s = re.sub(r"goTo\('[^']*\?from=[^']*'\)|goTo\('[^']*#case-[^']*'\)", f"goTo('{cat_page}#case-{case_id}')", s)
    open(path, "w").write(s)
    print(f"patched {page} → {cat_page}#case-{case_id}")


# ── Home page: the Selected Work cards right after the intro, then "Explore more": an accordion of the
# other categories on white. Opening Projects or Thought shows a plain list; Play shows a small row of
# thumbnails. Written between the home-work markers in index.html.
# HOME_WORK = False drops the big Selected Work cards (Selected Work becomes an accordion row too).
HOME_WORK = True


def css_between(start, end):
    i = CSS.index(start)
    return CSS[i:CSS.index(end, i)]


MORE_CSS = """
    .more { background: var(--white); color: var(--ink); text-transform: none; font-family: var(--grotesk);
      padding: clamp(64px, 9vw, 120px) clamp(24px, 7vw, 160px) clamp(48px, 7vw, 96px); }
    /* on computers the accordion is a screen of its own, so the scroll glides Selected Work → here → contact */
    /* (top-aligned, not centered: centering made opening a lower row push the rows above it upward) */
    @media (min-width: 761px) { .more { min-height: 100vh; min-height: 100svh; padding-top: clamp(96px, 30vh, 280px); } }
    /* no scroll anchoring on the home page: opening a row would otherwise make the browser scroll to keep
       whatever it anchored on (the blue panel above, or the contact form below) in place */
    html { overflow-anchor: none; }
    /* the open lists line up with the category names, past the dot */
    .more { --acc-size: clamp(30px, 4vw, 58px); --acc-indent: calc(var(--acc-size) * 0.54); }
    .acc-inner > * { margin-left: var(--acc-indent) !important; }
    .acc { border-top: 1px solid color-mix(in srgb, var(--ink) 16%, transparent); scroll-margin-top: 24px; }
    .acc:last-of-type { border-bottom: 1px solid color-mix(in srgb, var(--ink) 16%, transparent); }

    /* the header row: dot · name · subtitle · count · plus */
    .acc-btn { width: 100%; display: flex; align-items: center; gap: 8px clamp(14px, 1.6vw, 24px); padding: clamp(18px, 2.2vw, 28px) 0;
      background: none; border: 0; color: inherit; font: inherit; text-align: left; cursor: pointer; }
    .acc-name { display: flex; align-items: center; gap: 0.32em; font-size: var(--acc-size); font-weight: 700; letter-spacing: -0.045em; line-height: 1; }
    .acc-dot { width: 0.22em; height: 0.22em; border-radius: 50%; background: var(--cat); flex: none; }
    /* with the traveling dot running, the row dots only hold its landing spots */
    .has-travel-dot .acc-dot, .has-travel-dot .touch-dot { visibility: hidden; }
    .travel-dot { position: fixed; left: 0; top: 0; z-index: 500; border-radius: 50%; pointer-events: none; opacity: 0; background: var(--ink);
      transition: background-color 0.35s ease, opacity 0.25s ease; will-change: transform; }
    .travel-dot.is-on { opacity: 1; }
    .acc-tag { font-family: var(--font-body, 'Inter', sans-serif); font-size: 15px; opacity: 0.6; }
    .acc-icon { position: relative; width: 18px; height: 18px; flex: none; margin-left: auto; }
    .acc-icon::before, .acc-icon::after { content: ''; position: absolute; left: 0; right: 0; top: 50%; height: 1.5px; margin-top: -0.75px; background: currentColor; transition: transform 0.35s cubic-bezier(0.32, 0.72, 0, 1); }
    .acc-icon::after { transform: rotate(90deg); }
    .acc-btn[aria-expanded="true"] .acc-icon::after { transform: rotate(0deg); }
    .acc-btn:focus-visible { outline: 2px solid var(--ink); outline-offset: 4px; border-radius: 2px; }

    /* the panel opens by animating its row from 0 to its full height */
    .acc-panel { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.45s cubic-bezier(0.32, 0.72, 0, 1); }
    .acc.is-open .acc-panel { grid-template-rows: 1fr; }
    .acc-inner { overflow: hidden; min-height: 0; }
    .acc-panel[hidden] { display: none; }

    .acc h3 { margin: 0; font: inherit; }
    .acc-all { margin: -8px 0 clamp(24px, 3vw, 36px); font-size: 14px; }
    .acc-all a { color: inherit; text-decoration: none; border-bottom: 1.5px solid var(--cat); padding-bottom: 1px; }
    .acc-all a:hover { border-bottom-width: 3px; }
    .acc-all a:focus-visible { outline: 2px solid var(--ink); outline-offset: 3px; }

    /* Projects / Thought: a plain list */
    .list { list-style: none; margin: 0 0 clamp(22px, 3vw, 36px); }
    .list-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2fr) 130px; gap: 4px clamp(16px, 2.4vw, 36px); align-items: baseline;
      padding: 13px 0; border-top: 1px solid color-mix(in srgb, var(--ink) 9%, transparent); color: inherit; text-decoration: none; }
    .list-name { font-size: clamp(17px, 1.35vw, 20px); font-weight: 600; letter-spacing: -0.015em; line-height: 1.25; }
    .list-desc { font-family: var(--font-body, 'Inter', sans-serif); font-size: 15px; line-height: 1.45; opacity: 0.72; }
    .list-end { justify-self: end; font-family: var(--font-body, 'Inter', sans-serif); font-size: 13px; opacity: 0.55; white-space: nowrap; }
    .list-end svg { display: block; width: 18px; height: 18px; transition: transform 0.25s ease; }
    .list-name { text-decoration: underline; text-decoration-color: transparent; text-decoration-thickness: 2px; text-underline-offset: 4px; transition: text-decoration-color 0.2s ease; }
    a.list-row:hover .list-name, a.list-row:focus-visible .list-name { text-decoration-color: var(--cat); }
    a.list-row:hover .list-end, a.list-row:focus-visible .list-end { opacity: 1; }
    a.list-row:hover .list-end svg { transform: translateX(3px); }
    a.list-row:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }

    /* Play: hovering a row floats a small preview of its photo beside the cursor (mouse only) */
    .preview { position: fixed; left: 0; top: 0; z-index: 480; width: clamp(180px, 16vw, 260px); aspect-ratio: 4 / 3; border-radius: 6px; overflow: hidden;
      pointer-events: none; opacity: 0; transform: translate(-9999px, 0); transition: opacity 0.2s ease; box-shadow: 0 10px 30px rgba(0,0,0,0.18); }
    .preview.is-on { opacity: 1; }
    .preview img { width: 100%; height: 100%; object-fit: cover; display: block; }

    @media (max-width: 760px) {
      .more { padding-left: 24px; padding-right: 24px; }
      .acc-tag { display: none; }
      .list-row { grid-template-columns: minmax(0, 1fr) auto; }
      .list-desc { grid-column: 1 / -1; grid-row: 2; font-size: 14px; }
    }
    @media (prefers-reduced-motion: reduce) {
      .acc-panel, .acc-icon::before, .acc-icon::after, .list-row, .list-end svg, .preview { transition: none; }
    }
"""

MORE_JS = """
    /* Explore more: each category opens and closes; arriving at #projects / #thought / #play (from the
       top menu or a category page) opens that one */
    (function () {
      const accs = [...document.querySelectorAll(".acc")];
      const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      function set(acc, open) {
        const btn = acc.querySelector(".acc-btn"), panel = acc.querySelector(".acc-panel");
        btn.setAttribute("aria-expanded", String(open));
        clearTimeout(acc._t);
        if (open) {
          panel.hidden = false;
          void panel.offsetHeight;            // lay out the closed state first so the opening animates
          acc.classList.add("is-open");
        } else {
          acc.classList.remove("is-open");
          acc._t = setTimeout(() => { panel.hidden = true; }, reduce ? 0 : 450);   // hidden again so its links leave the tab order
        }
      }
      accs.forEach((acc) => acc.querySelector(".acc-btn").addEventListener("click", () =>
        set(acc, acc.querySelector(".acc-btn").getAttribute("aria-expanded") !== "true")));
      const openFor = (id) => { const acc = accs.find((a) => a.id === id); if (acc) set(acc, true); };
      openFor(location.hash.slice(1));
      document.addEventListener("click", (e) => {
        const a = e.target.closest('.top-nav a[data-cat]');
        if (a) openFor(a.dataset.cat);
      });
    })();

    /* Play previews: a small photo follows the cursor over a Play row */
    (function () {
      if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
      const rows = document.querySelectorAll(".list-row[data-preview]");
      if (!rows.length) return;
      const box = document.createElement("div");
      box.className = "preview";
      box.setAttribute("aria-hidden", "true");
      const img = document.createElement("img");
      img.alt = "";
      box.appendChild(img);
      document.body.appendChild(box);
      const place = (e) => { box.style.transform = `translate(${e.clientX + 24}px, ${e.clientY - box.offsetHeight / 2}px)`; };
      rows.forEach((row) => {
        new Image().src = row.dataset.preview;                    // warm the cache so the preview appears at once
        row.addEventListener("mouseenter", (e) => { img.src = row.dataset.preview; place(e); box.classList.add("is-on"); });
        row.addEventListener("mousemove", place);
        row.addEventListener("mouseleave", () => box.classList.remove("is-on"));
      });
      window.addEventListener("scroll", () => box.classList.remove("is-on"), { passive: true });
    })();

    /* one traveling dot: it is the Selected Work rail's dot; in the accordion it jumps to the dot of the
       row you hover (or the open one); at "Get in touch" it lands as a blue period. */
    window.addEventListener("DOMContentLoaded", function () {
      const more = document.getElementById("more"), contact = document.getElementById("contact");
      const railDot = document.querySelector(".home-work .rail-dot"), rail = railDot && railDot.closest(".rail");
      const bDot = document.querySelector(".building-section .rail-dot"), bRail = bDot && bDot.closest(".rail");   // Currently Building
      const period = document.querySelector(".touch-dot");
      if (!more) return;
      const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const css = getComputedStyle(document.documentElement);
      const color = (k) => css.getPropertyValue("--c-" + k).trim();
      const dot = document.createElement("span");
      dot.className = "travel-dot";
      dot.setAttribute("aria-hidden", "true");
      document.body.appendChild(dot);
      document.documentElement.classList.add("has-travel-dot");
      if (railDot) railDot.style.opacity = "0";
      if (bDot) bDot.style.opacity = "0";

      const accs = [...more.querySelectorAll(".acc")];
      let hovered = null, lastAcc = accs[0], last = null;
      accs.forEach((acc) => {
        const btn = acc.querySelector(".acc-btn");
        const on = () => { hovered = acc; lastAcc = acc; };
        const off = () => { if (hovered === acc) hovered = null; };
        btn.addEventListener("mouseenter", on); btn.addEventListener("focus", on);
        btn.addEventListener("mouseleave", off); btn.addEventListener("blur", off);
      });

      // where the dot should be right now: [element to sit on, its color]
      function target() {
        const vh = window.innerHeight;
        if (period && contact && contact.getBoundingClientRect().top < vh * 0.6) return [period, color("work")];   // lands blue
        if (more.getBoundingClientRect().top < vh * 0.62) {
          const open = accs.find((a) => a.querySelector(".acc-btn").getAttribute("aria-expanded") === "true");
          const acc = hovered || open || lastAcc;
          lastAcc = acc;
          return [acc.querySelector(".acc-dot"), color(acc.dataset.cat)];
        }
        if (bRail && bRail.classList.contains("is-on")) return [bDot, getComputedStyle(bRail).getPropertyValue("--on-cat").trim()];   // the pink section's text color
        if (rail && rail.classList.contains("is-on")) return [railDot, "#FFFFFF"];
        return [null, null];
      }

      let x = 0, y = 0, size = 8, shown = false, settled = false, current = null;
      function update() {
        const [el, c] = target();
        if (!el) {
          if (shown) { dot.classList.remove("is-on"); shown = false; }
        } else {
          const r = el.getBoundingClientRect();
          const tx = r.left + r.width / 2, ty = r.top + r.height / 2, ts = r.width;
          if (el !== current) { current = el; settled = false; }
          if (!shown || reduce || settled) { x = tx; y = ty; size = ts; }      // follow exactly while scrolling
          else {                                                               // glide over to a new spot
            x += (tx - x) * 0.16; y += (ty - y) * 0.16; size += (ts - size) * 0.16;
            if (Math.abs(tx - x) < 0.5 && Math.abs(ty - y) < 0.5 && Math.abs(ts - size) < 0.3) settled = true;
          }
          if (c) dot.style.backgroundColor = c;
          dot.style.width = dot.style.height = size + "px";
          dot.style.transform = `translate(${x - size / 2}px, ${y - size / 2}px)`;
          if (!shown) { dot.classList.add("is-on"); shown = true; }
        }
      }
      // every frame for the glides, and on every scroll / resize / hover so it never lags behind
      const loop = () => { update(); requestAnimationFrame(loop); };
      ["scroll", "resize"].forEach((ev) => window.addEventListener(ev, update, { passive: true }));
      more.addEventListener("pointerover", update);
      update();
      requestAnimationFrame(loop);
    });
"""


def more_panel(key, cards):
    e = html.escape
    out = ""
    for c in cards:
        desc = c["tag"] if key == "play" else (c.get("desc") or c["tag"])
        inner = f'<span class="list-name">{e(c["name"])}</span><span class="list-desc">{e(desc)}</span>'
        preview = f' data-preview="{c["img"]}"' if key == "play" and c.get("img") else ""
        if c.get("href"):
            out += f'                <li><a class="list-row" href="{c["href"]}"{preview}>{inner}<span class="list-end">{ARROW_RIGHT}</span></a></li>\n'
        else:
            out += f'                <li><div class="list-row">{inner}<span class="list-end">{e(c.get("soon", "Coming soon"))}</span></div></li>\n'
    return f'              <ul class="list">\n{out}              </ul>\n'


def explore_more():
    e = html.escape
    rows = ""
    for key, page, title, tag in CATEGORIES:
        if key == "work" and HOME_WORK:
            continue
        cards = cards_for(key)
        rows += f"""        <div class="acc" id="{key}" data-cat="{key}">
          <h3><button class="acc-btn" type="button" aria-expanded="false" aria-controls="{key}-panel">
            <span class="acc-name"><span class="acc-dot" aria-hidden="true"></span>{e(title)}</span><span class="acc-tag">{e(tag)}</span>
            <span class="acc-icon" aria-hidden="true"></span>
          </button></h3>
          <div class="acc-panel" id="{key}-panel" role="region" aria-label="{e(title)}" hidden>
            <div class="acc-inner">
{more_panel(key, cards)}{"" if key in COMING_SOON else f'              <p class="acc-all"><a href="{page}">See all {e(title)} →</a></p>' + chr(10)}            </div>
          </div>
        </div>
"""
    return f"""<section class="more" id="more" aria-label="Projects, Thought and Play">
        <div class="more-inner">
{rows}        </div>
      </section>
      """


# What sits between Currently Building and the contact form on the home page:
#   "latest"    — one orange panel for the newest Thought piece (the first one with a link)
#   "accordion" — the Projects / Thought / Play accordion ("Explore more"), archived for now; set this to bring it back
HOME_MORE = "latest"
LATEST_TITLE = "Latest Thoughts"

LATEST_CSS = """
    /* Latest Thoughts: one screen in Thought orange, the newest piece as a single card */
    .latest { position: relative; background: var(--cat); color: var(--on-cat); text-transform: none; font-family: var(--grotesk);
      display: flex; flex-direction: column; }
    /* white text on the orange (the rest of the site keeps dark text on Thought orange) */
    .latest[data-cat] { --on-cat: #FFFFFF; }
    .latest .showcase-head { min-height: 0; padding-top: clamp(96px, 14vh, 160px); }
    .latest .case { flex: 1; min-height: 0; padding-top: clamp(48px, 8vh, 96px); }
    @media (min-width: 761px) { .latest { min-height: 100vh; min-height: 100svh; } }
    .latest-meta { position: relative; font-family: var(--font-body, 'Inter', sans-serif); font-size: 14px; opacity: 0.75; }
    .latest .case-title { font-size: clamp(32px, 3.6vw, 56px); letter-spacing: -0.045em; line-height: 1; }
    .latest .case-head { align-items: flex-start; }
    .latest .case-arrow { top: 4px; }
    /* a visible panel (not just on hover): a faint fill that deepens when hovered */
    .latest .case-card { max-width: 820px; }
    .latest .case-bg, .latest .case-link { inset: clamp(-44px, -3vw, -24px); border-radius: 18px; }
    .latest .case-bg { opacity: 1; background: color-mix(in srgb, var(--on-cat) 7%, transparent); transition: background-color 0.3s ease; }
    .latest .case-card:hover .case-bg, .latest .case-card:has(.case-link:focus-visible) .case-bg { background: color-mix(in srgb, var(--on-cat) 13%, transparent); }
    .latest-icons { position: relative; display: flex; gap: clamp(10px, 1.4vw, 18px); }
    .latest-icons img { width: clamp(40px, 4.2vw, 60px); height: auto; aspect-ratio: 1; border-radius: 22.5%; display: block;
      box-shadow: 0 0 0 1px color-mix(in srgb, var(--on-cat) 12%, transparent); }
    @media (max-width: 760px) {
      .latest .showcase-head { padding: 72px 24px 0; }
      .latest .case { padding: 64px 40px 96px; }
      .latest .case-bg, .latest .case-link { inset: -22px; }
    }
"""


def latest_section():
    """the newest Thought piece as one orange panel (HOME_MORE = "latest")"""
    pieces = [c for c in CONTENT["thought"] if c.get("href")]
    if not pieces:
        return ""
    c, e = pieces[0], html.escape
    icons = "".join(f'<img src="images/thought/icon-{i}.png" alt="" width="60" height="60" loading="lazy">' for i in c.get("icons", []))
    icons = f'<div class="latest-icons" aria-hidden="true">{icons}</div>' if icons else ""
    meta = f'<p class="latest-meta">{e(c["meta"])}</p>' if c.get("meta") else ""
    return f"""<section class="latest showcase" id="more" data-cat="thought" aria-label="{e(LATEST_TITLE)}">
        <header class="showcase-head">
          <h2 class="showcase-title">{e(LATEST_TITLE)}</h2>
        </header>
        <section class="case" id="latest-{c["id"]}" aria-label="{e(c["name"])}">
          <article class="case-card is-live">
            <span class="case-bg" aria-hidden="true"></span>
            <a class="case-link" href="{c["href"]}" aria-label="Read {e(c["name"])}"></a>
            {meta}
            <div class="case-head">
              <h3 class="case-title">{e(c["name"])}</h3>
              <span class="case-arrow">{ARROW}</span>
            </div>
            <p class="case-desc">{e(c["desc"])}</p>
            {icons}
          </article>
        </section>
      </section>
      """


def build_home_work():
    path = os.path.join(ROOT, "index.html")
    s = open(path).read()
    a, b = "<!-- home-work:start", "<!-- home-work:end -->"
    i, j = s.index(a), s.index(b)
    accordion = HOME_MORE == "accordion"
    MORE_CSS_, MORE_JS_ = (MORE_CSS, MORE_JS) if accordion else (LATEST_CSS, "")
    work, css, js = "", MORE_CSS_, MORE_JS_
    if HOME_WORK:
        cards = cards_for("work")
        rail = "".join(f'          <a class="rail-link" href="#case-{c["id"]}">{html.escape(c["name"])}</a>\n' for c in cards)
        css = (css_between("/* ── showcase", "/* ── Thought")
               + "    .home-work { background: var(--cat); color: var(--on-cat); text-transform: none; }   /* the home page body is lowercase */\n"
               + "    .home-work .showcase-head { min-height: 0; padding-top: clamp(96px, 14vh, 160px); }\n"
               + "    @media (max-width: 900px) { .rail { display: none; } }\n"
               + "    @media (max-width: 760px) {\n"
               + "      .home-work .showcase-head { padding: 72px 24px 0; }\n"
               + "      .case { padding: 72px 24px; min-height: auto; }\n"
               + "      .case-bg, .case-link { inset: -12px; }\n    }\n"
               + "    @media (prefers-reduced-motion: reduce) {\n"
               + "      .rail, .rail-dot, .case-bg, .case-arrow, .case-tag, .case-soon { transition: none; }\n    }\n"
               + MORE_CSS_)
        css = css.replace("      .home-work .showcase-head { padding: 72px 24px 0; }\n",
                          "      .home-work .showcase-head, .building-section .showcase-head { padding: 72px 24px 0; }\n")
        js = SCRIPT[SCRIPT.index("    /* side rail"):SCRIPT.index("    /* back panel")] + MORE_JS_
        work = f"""<section class="home-work showcase" id="work" data-cat="work" aria-label="Selected Work">
        <header class="showcase-head">
          <h2 class="showcase-title">Selected Work</h2>
        </header>
        <nav class="rail" aria-label="Selected Work">
          <div class="rail-list">
{rail}          <span class="rail-dot" aria-hidden="true"></span>
          </div>
        </nav>
{"".join(card(c) for c in cards)}      </section>
{building_section()}      """
    block = f"""<style>
    {css}  </style>
      {work}{explore_more() if accordion else latest_section()}<script>
{js}      </script>
      """
    s = s[:i] + "<!-- home-work:start (generated by tools/build-category-pages.py) -->\n      " + block + s[j:]
    open(path, "w").write(s)
    print("wrote Selected Work + Explore more into index.html")

if __name__ == "__main__":
    for key, page, title, _ in CATEGORIES:
        build(key, page, title)
    for page, (key, case_id) in PROJECT_PAGES.items():
        patch_project_page(page, key, case_id)
    build_home_work()
    import runpy; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean-urls.py"), run_name="__main__")   # drop .html from links
