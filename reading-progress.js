/* Reading progress for writing posts: the category strip across the top of the page (theme.css,
   body[data-cat]::before) is hidden, and a solid bar in the same color grows from the left as you
   read. It's full when the end of the article text reaches the bottom of the
   screen, so the footer doesn't count.
   Use it on a post by adding <script src="../reading-progress.js"></script> before </body>.
   The text it measures is .prose (falls back to <main>). */
(function () {
  const text = document.querySelector(".prose") || document.querySelector("main");
  if (!text) return;

  const style = document.createElement("style");
  style.textContent =
    "body.has-progress::before{opacity:0;}" +   // no track: just the bar
    ".read-progress{position:fixed;top:0;left:0;right:0;height:6px;z-index:501;pointer-events:none;" +
    "background:var(--cat);transform-origin:0 50%;transform:scaleX(0);will-change:transform;}";
  document.head.append(style);

  const bar = document.createElement("div");
  bar.className = "read-progress";
  bar.setAttribute("role", "progressbar");
  bar.setAttribute("aria-label", "Reading progress");
  bar.setAttribute("aria-valuemin", "0");
  bar.setAttribute("aria-valuemax", "100");
  document.body.append(bar);
  document.body.classList.add("has-progress");

  let frame = 0;
  function update() {
    frame = 0;
    // full once you've scrolled far enough to see the article's last line
    const end = window.scrollY + text.getBoundingClientRect().bottom - window.innerHeight;
    const p = end <= 0 ? 1 : Math.min(1, Math.max(0, window.scrollY / end));
    bar.style.transform = "scaleX(" + p.toFixed(4) + ")";
    bar.setAttribute("aria-valuenow", String(Math.round(p * 100)));
  }
  const queue = () => { if (!frame) frame = requestAnimationFrame(update); };
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  window.addEventListener("load", queue);
  if ("ResizeObserver" in window) new ResizeObserver(queue).observe(text);   // lazy images change its height
  update();
})();
