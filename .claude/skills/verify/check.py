"""Browser check for the site. Exit 0 = pass. See SKILL.md."""
import argparse, functools, http.server, os, pathlib, shutil, sys, tempfile, threading
from collections import Counter
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
TABS = {"/": "tab-live", "/almanac": "tab-almanac", "/microclimate": "tab-pws", "/aerospace": "tab-aerospace"}
VIEWS = {"phone": (390, 844), "desktop": (1280, 900)}


class Pages(http.server.SimpleHTTPRequestHandler):
    """Serves files the way GitHub Pages does, including 404.html."""
    def send_error(self, code, *a, **k):
        if code != 404:
            return super().send_error(code, *a, **k)
        body = (ROOT / "404.html").read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="block every outside source")
    args = ap.parse_args()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Pages, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    out = pathlib.Path(tempfile.mkdtemp(prefix="rww-verify-"))
    fails, notes = [], Counter()
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    opts = {"executable_path": chrome} if chrome else {}
    if os.environ.get("HTTPS_PROXY"):
        opts["proxy"] = {"server": os.environ["HTTPS_PROXY"], "bypass": "127.0.0.1"}
    with sync_playwright() as p:
        browser = p.chromium.launch(**opts)
        for view, (w, h) in VIEWS.items():
            for theme in ("light", "dark"):
                for path, pane in TABS.items():
                    name = f"{view} {theme} {path}"
                    ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=theme)
                    page = ctx.new_page()
                    page.on("pageerror", lambda e, n=name: fails.append(f"{n}: script error: {e}"))
                    page.on("requestfailed", lambda r: None if r.url.startswith(base) else notes.update([urlparse(r.url).hostname]))
                    page.on("response", lambda r: notes.update([urlparse(r.url).hostname])
                            if r.status >= 400 and not r.url.startswith(base) else None)
                    # Never record test visits in the site's analytics
                    page.route("**/cdn.pendo.io/**", lambda r: r.abort())
                    if args.offline:
                        page.route(lambda u: not u.startswith((base, "data:", "blob:")), lambda r: r.abort())
                    page.goto(base + path, wait_until="domcontentloaded")
                    try:
                        page.wait_for_selector(f"#{pane}.active", timeout=8000)
                    except Exception:
                        fails.append(f"{name}: did not open {pane}")
                    page.wait_for_timeout(2500 if args.offline else 6000)
                    if page.evaluate("document.documentElement.dataset.theme") != theme:
                        fails.append(f"{name}: wrong theme")
                    # body clips overflow, so measure the elements instead of the page
                    wide = page.evaluate("""pane => {
                      const W = innerWidth, bad = [];
                      for (const e of document.querySelectorAll('#' + pane + ' *')) {
                        const r = e.getBoundingClientRect();
                        if (!r.width || r.right <= W + 2) continue;
                        let a = e.parentElement, ok = false;
                        for (; a && a !== document.body; a = a.parentElement)
                          if (getComputedStyle(a).overflowX !== 'visible') { ok = true; break; }
                        if (!ok) bad.push((e.id || e.className || e.tagName) + ' ' + Math.round(r.right));
                      }
                      return bad.slice(0, 3);
                    }""", pane)
                    if wide:
                        fails.append(f"{name}: runs off the right edge: {wide}")
                    text = page.inner_text(f"#{pane}")
                    if len(text.strip()) < 40:
                        fails.append(f"{name}: tab is nearly empty")
                    for bad in ("undefined", "NaN", "[object Object]"):
                        if bad in text:
                            fails.append(f"{name}: shows '{bad}'")
                    page.screenshot(path=str(out / f"{view}-{theme}-{pane}.png"), full_page=True)
                    ctx.close()
        browser.close()
    server.shutdown()
    print("Screenshots:", out)
    if notes and not args.offline:
        print("Blocked or rate-limited sources:", ", ".join(f"{k} x{v}" for k, v in notes.most_common()))
    for f in dict.fromkeys(fails):
        print("FAIL", f)
    print("FAIL" if fails else "PASS", f"({len(VIEWS) * 2 * len(TABS)} page loads{', offline' if args.offline else ''})")
    return bool(fails)


if __name__ == "__main__":
    sys.exit(main())
