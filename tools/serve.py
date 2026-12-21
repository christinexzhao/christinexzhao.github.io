#!/usr/bin/env python3
"""Local preview server that behaves like GitHub Pages for clean URLs: /nyt serves nyt.html.

Usage:  python3 tools/serve.py [port]     (default 8765, serves the site folder)
"""
import http.server, os, sys
from urllib.parse import urlsplit, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"Serving {ROOT} at http://localhost:{port}/")
    http.server.ThreadingHTTPServer(("", port), Handler).serve_forever()
