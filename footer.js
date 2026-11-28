/* ── Shared footer ───────────────────────────────────────────────────────────
   Keeps the footer to one thin line: "Christine Zhao © 2026" on the left, the icons
   on the right. On every page except the home page it also adds a "get in touch →"
   link that jumps to the contact form at the end of the home page (index.html#contact). */
(function () {
  const inSubfolder = /\/thought\//.test(location.pathname);
  const onHome = !!document.getElementById("contact");
  const href = (inSubfolder ? "../" : "") + "index.html#contact";

  // the home page already ends with the contact form, so it doesn't need the link
  document.querySelectorAll("footer.site-footer").forEach((footer) => {
    if (onHome) return;
    const icons = footer.querySelector(".footer-icons");
    if (!icons || icons.querySelector(".footer-contact-link")) return;
    const link = document.createElement("a");
    link.className = "footer-contact-link";
    link.href = href;
    link.textContent = "Get in touch →";
    icons.prepend(link);
    // wrap "Christine Zhao © 2026" so phones can swap it for the link (theme.css)
    footer.classList.add("has-contact");
    [...footer.childNodes].forEach((n) => {
      if (n.nodeType === 3 && n.textContent.trim()) {
        const copy = document.createElement("span");
        copy.className = "footer-copy";
        copy.textContent = n.textContent.trim();
        n.replaceWith(copy);
      }
    });
  });
})();

/* ── Star hole-punch ─────────────────────────────────────────────────────────
   Click (or tap) anywhere on the black of the footer to punch a hole shaped like a
   C, then a Z, alternating: the hole shows
   one of the four theme colors, and the black star-shaped piece pops out and falls
   off the screen, like paper from a hole puncher. Links in the footer still work
   normally. Only the newest holes are kept so the footer never fills up. */
(function () {
  const MAX_STARS = 40;
  const css = getComputedStyle(document.documentElement);
  const KEYS = ["work", "projects", "thought", "play"];
  const colorOf = (k) => css.getPropertyValue("--c-" + k).trim();
  if (!colorOf("work")) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  // punches alternate between the C and Z shapes (masks + width÷height ratios live in theme.css)
  const LETTERS = ["c", "z"];
  const ratio = (l) => parseFloat(css.getPropertyValue("--ratio-" + l)) || 1;
  let punches = 0;
  // the next hole's color is chosen ahead of time so the cursor can preview it
  const pickKey = (prev) => {
    const options = KEYS.filter((k) => k !== prev);             // never the same color twice in a row
    return options[Math.floor(Math.random() * options.length)];
  };
  let nextKey = pickKey(null);
  const updateCursors = () => document.querySelectorAll("footer.can-punch").forEach((f) => {
    f.dataset.next = LETTERS[punches % LETTERS.length];
    f.dataset.nextColor = nextKey;
  });

  /* the punched-out piece: a black star that pops out of the hole and falls off the screen */
  function dropPiece(x, y, size, spin, letter) {
    if (reduceMotion.matches || !Element.prototype.animate) return;
    const piece = document.createElement("span");
    piece.className = "punch-piece punch-" + letter;
    piece.setAttribute("aria-hidden", "true");
    piece.innerHTML = '<span class="punch-piece-shape"></span>';
    piece.style.cssText = `left:${x}px;top:${y}px;width:${size * ratio(letter)}px;height:${size}px;`;
    document.body.appendChild(piece);

    const rot = parseFloat(spin) || 0;
    const drift = (Math.random() - 0.5) * 140;                 // sideways drift, px
    const turn = (Math.random() < 0.5 ? -1 : 1) * (180 + Math.random() * 270);
    const fall = window.innerHeight - y + size * 3;            // far enough to leave the window
    const at = (dx, dy, r, s) => `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) rotate(${r}deg) scale(${s})`;
    const anim = piece.animate(
      [
        { transform: at(0, 0, rot, 1), easing: "cubic-bezier(0.2, 0.7, 0.3, 1)" },
        { transform: at(drift * 0.15, -16, rot + turn * 0.12, 1.18), offset: 0.2, easing: "cubic-bezier(0.55, 0, 1, 0.45)" },
        { transform: at(drift, fall, rot + turn, 0.95) },
      ],
      { duration: 1100 + Math.random() * 300, fill: "forwards" },
    );
    anim.onfinish = () => piece.remove();
  }

  document.querySelectorAll("footer.site-footer").forEach((footer) => {
    footer.classList.add("can-punch");
    footer.dataset.next = LETTERS[punches % LETTERS.length];   // cursor previews the next letter…
    footer.dataset.nextColor = nextKey;                         // …in the next hole's color
    footer.addEventListener("pointerdown", (e) => {
      if (e.button !== 0 || e.target.closest("a, button, input, textarea")) return;
      const box = footer.getBoundingClientRect();
      const star = document.createElement("span");
      const letter = LETTERS[punches++ % LETTERS.length];

      star.className = "punch-star punch-" + letter;
      star.setAttribute("aria-hidden", "true");
      const size = 30 + Math.random() * 18;               // height 30–48px; width follows the logo's shape
      const color = colorOf(nextKey);                       // the color the cursor was previewing
      nextKey = pickKey(nextKey);
      star.style.cssText =
        `left:${e.clientX - box.left}px;top:${e.clientY - box.top}px;` +
        `width:${size * ratio(letter)}px;height:${size}px;background:${color};` +
        `--spin:${Math.round(Math.random() * 72 - 36)}deg;`;
      footer.appendChild(star);
      const stars = footer.querySelectorAll(".punch-star");
      if (stars.length > MAX_STARS) stars[0].remove();
      dropPiece(e.clientX, e.clientY, size, star.style.getPropertyValue("--spin"), letter);
      updateCursors();
    });
  });
})();
