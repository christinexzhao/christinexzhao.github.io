#!/usr/bin/env python3
"""Local preview server that behaves like GitHub Pages for clean URLs: /nyt serves nyt.html.

Usage:  python3 tools/serve.py [port]     (default 8765, serves the site folder)

Edit mode: open a page that loads edit.js with ?edit on the end (e.g. /thought/top-5-app-picks-2026?edit),
change the text on the page, and press Save (or ⌘S). The browser sends each editable region back here,
and this server writes it into the page's HTML file between its <!--edit:NAME--> … <!--/edit:NAME-->
markers. Nothing outside the markers is touched, and the previous version is kept in .edit-backups/.
Saving only works from this computer; the live site (GitHub Pages) can't save anything.
"""
import http.server, json, os, re, sys, time
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUPS = os.path.join(ROOT, ".edit-backups")
LOCAL_HOSTS = {"localhost", "127.0.0.1", "[::1]"}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def translate_path(self, path):
        real = super().translate_path(path)
        # like GitHub Pages: a real file or folder wins; otherwise try the same name + .html
        if not os.path.exists(real) and os.path.isfile(real + ".html"):
            return real + ".html"
        return real

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")   # always show the latest build while previewing
        super().end_headers()

    # ── edit mode: POST /__save ──
    def reply(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlsplit(self.path).path != "/__save":
            return self.reply(404, {"error": "not found"})
        # only this computer, only pages served by this server (blocks other sites and other devices)
        origin = urlsplit(self.headers.get("Origin", ""))
        if (self.client_address[0] not in ("127.0.0.1", "::1")
                or origin.hostname not in {h.strip("[]") for h in LOCAL_HOSTS}
                or origin.port != self.server.server_port
                or not self.headers.get("Content-Type", "").startswith("application/json")):
            return self.reply(403, {"error": "saving only works from this computer's preview"})
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            page, regions, loaded = data["page"], data["regions"], data.get("loaded")
        except Exception:
            return self.reply(400, {"error": "bad request"})

        file = os.path.realpath(self.translate_path(page))
        if not (file.startswith(ROOT + os.sep) and file.endswith(".html") and os.path.isfile(file)):
            return self.reply(400, {"error": "not a page in this site"})
        # refuse to overwrite a file that changed on disk after the page was opened
        if loaded and int(os.path.getmtime(file)) > int(loaded):
            return self.reply(409, {"error": "this file changed on disk since you opened it — copy your edits, reload, and try again"})

        src = open(file, encoding="utf-8").read()
        out = src
        for name, html in regions.items():
            if not re.fullmatch(r"[a-z0-9-]+", name):
                return self.reply(400, {"error": f"bad region name {name!r}"})
            pat = re.compile(rf"(<!--edit:{name}-->)(.*?)(<!--/edit:{name}-->)", re.S)
            if len(pat.findall(out)) != 1:
                return self.reply(400, {"error": f"region {name!r} not found in the file"})
            out = pat.sub(lambda m: m.group(1) + html + m.group(3), out)

        if out != src:
            os.makedirs(BACKUPS, exist_ok=True)
            rel = os.path.relpath(file, ROOT).replace(os.sep, "__")
            with open(os.path.join(BACKUPS, f"{time.strftime('%Y%m%d-%H%M%S')}__{rel}"), "w", encoding="utf-8") as f:
                f.write(src)
            with open(file, "w", encoding="utf-8") as f:
                f.write(out)
        self.reply(200, {"ok": True, "changed": out != src,
                         "mtime": int(os.path.getmtime(file))})


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"Serving {ROOT} at http://localhost:{port}/")
    http.server.ThreadingHTTPServer(("", port), Handler).serve_forever()
