/* Edit mode for the local preview (tools/serve.py).
   Open a page with ?edit on the end, click into the text and type, then Save (or ⌘S / Ctrl+S).
   Each element with data-edit="name" is editable; its contents are written back into the HTML file
   between <!--edit:name--> and <!--/edit:name-->. On the live site this script does nothing. */
(function () {
  const params = new URLSearchParams(location.search);
  if (!params.has("edit") || !["localhost", "127.0.0.1", "[::1]"].includes(location.hostname)) return;

  const regions = [...document.querySelectorAll("[data-edit]")];
  if (!regions.length) return;

  let loaded = null;        // the file's modified time when the page was opened
  let saved = {};           // what's on disk now, per region
  let dirty = false;

  /* the region's HTML as it should go in the file: only what sits between its two marker comments
     (so whitespace outside them never piles up), without the editing attributes */
  function serialize(el) {
    const clone = el.cloneNode(true);
    clone.querySelectorAll("[contenteditable]").forEach((n) => n.removeAttribute("contenteditable"));
    const kids = [...clone.childNodes];
    const isMark = (n, end) => n.nodeType === Node.COMMENT_NODE && n.data === (end ? "/" : "") + "edit:" + el.dataset.edit;
    const a = kids.findIndex((n) => isMark(n, false));
    const b = kids.findIndex((n) => isMark(n, true));
    const inner = kids.slice(a < 0 ? 0 : a + 1, b < 0 ? kids.length : b);
    const box = document.createElement("div");
    inner.forEach((n) => box.append(n));
    // the browser copies colors/sizes inline when you bold, italicize or join lines: keep only the tags
    box.querySelectorAll("[style]").forEach((n) => n.removeAttribute("style"));
    box.querySelectorAll("span:not([class]):not([id]), font").forEach((n) => n.replaceWith(...n.childNodes));
    box.querySelectorAll("b b, b strong, strong b, strong strong, i i, em i, i em").forEach((n) => n.replaceWith(...n.childNodes));
    box.querySelectorAll("b").forEach((n) => { const s = document.createElement("strong"); s.append(...n.childNodes); n.replaceWith(s); });
    box.querySelectorAll("i").forEach((n) => { const s = document.createElement("em"); s.append(...n.childNodes); n.replaceWith(s); });
    // a paragraph added with Enter goes on its own line in the file, indented like its neighbours
    const indent = (el.innerHTML.match(/\n([ \t]+)</) || ["", ""])[1];
    return box.innerHTML.replace(/(<\/(?:p|h2|figure|dl|blockquote)>)(?=<(?:p|h2|figure|dl|blockquote)\b)/g, "$1\n" + indent);
  }

  /* ── toolbar ── */
  const bar = document.createElement("div");
  bar.setAttribute("role", "status");
  bar.style.cssText = "position:fixed;right:20px;bottom:20px;z-index:9999;display:flex;align-items:center;gap:14px;" +
    "padding:10px 12px 10px 16px;border-radius:999px;background:#1A1A1A;color:#FAFAF8;" +
    "font:500 13px/1 'Host Grotesk',system-ui,sans-serif;letter-spacing:0.02em;text-transform:none;" +
    "box-shadow:0 6px 24px rgba(0,0,0,0.18);";
  const label = document.createElement("span");
  const btn = document.createElement("button");
  btn.type = "button";
  btn.textContent = "Save";
  btn.style.cssText = "border:0;border-radius:999px;padding:8px 16px;background:#FAFAF8;color:#1A1A1A;" +
    "font:600 13px/1 'Host Grotesk',system-ui,sans-serif;cursor:pointer;";
  bar.append(label, btn);
  document.body.append(bar);

  function setState(text, canSave) {
    label.textContent = text;
    btn.disabled = !canSave;
    btn.style.opacity = canSave ? "1" : "0.45";
    btn.style.cursor = canSave ? "pointer" : "default";
  }

  /* ── make the regions editable ── */
  const style = document.createElement("style");
  style.textContent =
    "[data-edit]{outline:1.5px dashed rgba(0,0,0,0.18);outline-offset:6px;border-radius:2px;}" +
    "[data-edit]:focus-within{outline-color:rgba(0,0,0,0.45);}" +
    "[data-edit] [contenteditable=false]{cursor:default;}";
  document.head.append(style);

  document.execCommand("defaultParagraphSeparator", false, "p");
  document.execCommand("styleWithCSS", false, false);   // ⌘B / ⌘I make <b>/<i>, not styled spans
  regions.forEach((el) => {
    el.contentEditable = "true";
    el.spellcheck = true;
    // images, screenshots, icons and ratings stay as they are (ask Claude to change those)
    el.querySelectorAll("img, figure, dl, .app-icon").forEach((n) => (n.contentEditable = "false"));
    saved[el.dataset.edit] = serialize(el);
    el.addEventListener("input", () => {
      dirty = regions.some((r) => serialize(r) !== saved[r.dataset.edit]);
      setState(dirty ? "Unsaved changes" : "Editing", dirty);
    });
    // paste as plain text, so no outside formatting comes along
    el.addEventListener("paste", (e) => {
      e.preventDefault();
      document.execCommand("insertText", false, e.clipboardData.getData("text/plain"));
    });
  });
  setState("Editing", false);

  fetch(location.pathname, { method: "HEAD", cache: "no-store" }).then((r) => {
    const lm = r.headers.get("Last-Modified");
    if (lm) loaded = Math.floor(Date.parse(lm) / 1000);
  });

  async function save() {
    if (!dirty) return;
    const changed = {};
    regions.forEach((r) => {
      const html = serialize(r);
      if (html !== saved[r.dataset.edit]) changed[r.dataset.edit] = html;
    });
    setState("Saving…", false);
    try {
      const res = await fetch("/__save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ page: location.pathname, regions: changed, loaded }),
      });
      const out = await res.json();
      if (!res.ok) throw new Error(out.error || res.statusText);
      Object.assign(saved, changed);
      loaded = out.mtime;
      dirty = false;
      setState("Saved ✓", false);
      setTimeout(() => { if (!dirty) setState("Editing", false); }, 2000);
    } catch (err) {
      setState("Not saved: " + err.message, true);
    }
  }

  btn.addEventListener("click", save);
  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "s") { e.preventDefault(); save(); }
  });
  window.addEventListener("beforeunload", (e) => { if (dirty) { e.preventDefault(); e.returnValue = ""; } });
})();
