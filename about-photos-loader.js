/* ── Shared: the list of photos in images/about me/ (never hardcoded) ──
   1. about-photos.json — filled in by GitHub Pages on every push
   2. on a local dev server, the folder listing
   3. opened straight from disk: about-photos.js (rebuild with python3 tools/update-about-photos.py)
   Usage: loadAboutPhotos(prefix).then(list => …)   prefix = "../" from a subfolder */
window.loadAboutPhotos = async function (prefix = "") {
  const FOLDER = "images/about me/";
  const IMAGE_EXT = /\.(jpe?g|png|webp|gif|avif)$/i;     // HEIC etc. don't display in most browsers
  const clean = (list) => [...new Set(list.map((p) => p.replace(/^\//, "")))].filter((p) => IMAGE_EXT.test(p));
  if (location.protocol.startsWith("http")) {
    try {
      const r = await fetch(prefix + "about-photos.json", { cache: "no-cache" });
      const list = clean(await r.json());
      if (list.length) return list.map((p) => prefix + p);
    } catch (e) {}
    try {
      const r = await fetch(encodeURI(prefix + FOLDER));
      if (r.ok) {
        const doc = new DOMParser().parseFromString(await r.text(), "text/html");
        const list = clean([...doc.querySelectorAll("a[href]")]
          .map((a) => decodeURIComponent(a.getAttribute("href")).split("/").filter(Boolean).pop() || "")
          .sort()
          .map((name) => FOLDER + name));
        if (list.length) return list.map((p) => prefix + p);
      }
    } catch (e) {}
  }
  return clean(window.ABOUT_PHOTOS || []).map((p) => prefix + p);
};

/* web-sized copy made by tools/update-about-photos.py (falls back to the original if missing) */
window.aboutFlashCopy = function (path) {
  const m = path.match(/^(.*?)images\/about me\/(.+?)\.[^.\/]+$/);
  return m ? m[1] + "images/about-flash/" + m[2] + ".jpg" : path;
};
