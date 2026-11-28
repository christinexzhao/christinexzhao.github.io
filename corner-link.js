/* ── Corner link ("About" on the home page, "Home" elsewhere): same color effect as the name ──
   Hovering (or focusing) colors every letter from the four theme colors, no two neighbors
   alike; the colors hold 2s after the pointer leaves, then fade back. On a full-color category
   page, that page's own color is left out so no letter disappears into the background. */
(function () {
  const HOLD = 2000;
  const css = getComputedStyle(document.documentElement);
  let palette = ["--c-work", "--c-projects", "--c-thought", "--c-play"].map((v) => css.getPropertyValue(v).trim());
  const pageCat = document.body.dataset.page;               // only set on the full-color category pages
  if (pageCat) {
    const own = css.getPropertyValue("--c-" + pageCat).trim();
    palette = palette.filter((c) => c !== own);
  }

  document.querySelectorAll(".corner-link").forEach((link) => {
    const word = link.textContent.trim();
    link.textContent = "";
    link.classList.add("corner-link--color");
    const sr = document.createElement("span");
    sr.className = "sr-only";
    sr.textContent = word;
    const vis = document.createElement("span");
    vis.setAttribute("aria-hidden", "true");
    const chars = [...word].map((letter) => {
      const el = document.createElement("span");
      el.className = "ch";
      el.textContent = letter;
      vis.appendChild(el);
      return { el, color: null };
    });
    link.append(sr, vis);

    let timer = 0;
    function colorAll() {
      clearTimeout(timer);
      if (chars.some((c) => c.color)) return;              // still holding from last time
      chars.forEach((c, i) => {
        const prev = chars[i - 1] && chars[i - 1].color;
        const options = palette.filter((p) => p !== prev);
        c.color = options[Math.floor(Math.random() * options.length)];
        c.el.classList.add("is-hit");
        c.el.style.color = c.color;
      });
    }
    function release() {
      clearTimeout(timer);
      timer = setTimeout(() => {
        chars.forEach((c) => { c.el.classList.remove("is-hit"); c.el.style.color = ""; c.color = null; });
      }, HOLD);
    }
    link.addEventListener("pointerenter", colorAll);
    link.addEventListener("focus", colorAll);
    link.addEventListener("pointerleave", release);
    link.addEventListener("blur", release);
  });
})();
