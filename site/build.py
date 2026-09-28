#!/usr/bin/env python3
"""Builds the Salon Ledger website into website/ from content.py. Stdlib only.

    python3 site/build.py               write the site
    python3 site/build.py --check       exit 1 if the committed output is stale
    python3 site/build.py --sync-legal  re-fetch privacy and terms from legal.neuera.app

Links between pages are relative, so the same output works at the GitHub Pages
project URL today and at the custom domain later.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path
from urllib.parse import urldefrag, urljoin

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import content as C  # noqa: E402

ROOT = HERE.parent
CACHE = HERE / "legal_cache"
ARTICLE_RE = re.compile(
    r'<article\s+class="legal-document current-document"[\s\S]*?</article>', re.I)

# Every page of the site, by name: (output directory, link label).
PAGES = {
    "home": ("", "home page"),
    "support": ("support/", "support page"),
    "privacy": ("privacy/", "Privacy Policy"),
    "terms": ("terms/", "Terms of Use"),
}

CSS = """
:root{--bg:#fbf8f5;--fg:#23201d;--muted:#6b635c;--line:#e7dfd7;--card:#fff;
--accent:#b4436c;--accent-fg:#fff;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#171513;--fg:#f1ece7;--muted:#aaa198;
--line:#2f2a26;--card:#211e1b;--accent:#e98bae;--accent-fg:#171513;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent)}
.wrap{max-width:46rem;margin:0 auto;padding:0 16px}
header{border-bottom:1px solid var(--line)}
header .wrap{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
gap:8px 20px;padding-top:14px;padding-bottom:14px}
.brand{font-weight:700;color:var(--fg);text-decoration:none;display:flex;align-items:center;
gap:10px}
.brand svg{width:28px;height:28px}
nav{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:15px}
nav a{color:var(--muted);text-decoration:none}
nav a:hover,nav a[aria-current]{color:var(--fg)}
main{padding:40px 0 56px}
.eyebrow{margin:0 0 6px;color:var(--accent);font-weight:600;font-size:14px;
letter-spacing:.06em;text-transform:uppercase}
h1{font-size:clamp(30px,6vw,44px);line-height:1.15;margin:0 0 16px;letter-spacing:-.01em}
h2{font-size:24px;line-height:1.3;margin:44px 0 10px}
h3{font-size:18px;margin:0 0 8px}
.lede{font-size:19px;color:var(--muted);margin:0 0 20px}
.status{background:var(--card);border:1px solid var(--line);border-radius:12px;
padding:14px 16px;margin:24px 0 0}
.cols{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px}
.card ul{margin:0;padding-left:20px}
.card li+li{margin-top:8px}
dt{font-weight:600;margin-top:24px}
dd{margin:6px 0 0}
.note{color:var(--muted);font-size:15px;border-top:1px solid var(--line);padding-top:16px;
margin-top:32px}
.legal h1{font-size:28px}
.legal h2{font-size:21px}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:14px}
footer .wrap{display:flex;flex-wrap:wrap;gap:6px 18px;padding-top:20px;padding-bottom:28px}
footer a{color:var(--muted)}
""".strip()

LOGO = (
    '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="5" y="3" width="22" height="26" '
    'rx="4" fill="currentColor" opacity=".12"/><rect x="5" y="3" width="22" height="26" rx="4" '
    'fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 11h12M10 16h12M10 21h7" '
    'stroke="#b4436c" stroke-width="2.4" stroke-linecap="round"/></svg>'
)

FAVICON = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect x='4' y='2' width='24' height='28' rx='5' fill='%23b4436c'/%3E"
    "%3Cpath d='M10 11h12M10 16h12M10 21h7' stroke='white' stroke-width='2.6' "
    "stroke-linecap='round'/%3E%3C/svg%3E"
)


def base_url(domain: str | None) -> str:
    return f"https://{domain}/" if domain else C.PAGES_URL


class Page:
    """Links from one page: `prefix` turns a site path into a link from where it sits."""

    def __init__(self, prefix: str):
        self.prefix = prefix

    def href(self, name: str) -> str:
        return self.prefix + (PAGES[name][0] or "")

    def fill(self, text: str) -> str:
        """Expands {email} and {page:NAME} in a copy fragment."""
        email = f'<a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>'
        text = text.replace("{email}", email)
        return re.sub(
            r"\{page:(\w+)\}",
            lambda m: f'<a href="{self.href(m.group(1))}">{PAGES[m.group(1)][1]}</a>',
            text)


def page_for(path: str, absolute: str | None = None) -> Page:
    """A page at output directory `path` ("" or "support/"). The 404 page is served at
    arbitrary URLs, so it links absolutely instead."""
    if absolute:
        return Page(absolute)
    depth = path.count("/")
    return Page("../" * depth if depth else "./")


def layout(page: Page, *, title: str, desc: str, body: str, current: str | None,
           canonical: str | None, noindex: bool = False) -> str:
    def nav_link(name: str, label: str) -> str:
        here = ' aria-current="page"' if name == current else ""
        return f'<a href="{page.href(name)}"{here}>{label}</a>'

    head_extra = ""
    if canonical:
        head_extra += f'\n<link rel="canonical" href="{canonical}">'
        head_extra += f'\n<meta property="og:url" content="{canonical}">'
    if noindex:
        head_extra += '\n<meta name="robots" content="noindex">'
    esc = html.escape
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{C.APP_NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">{head_extra}
<meta name="theme-color" content="#fbf8f5" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#171513" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{FAVICON}">
<style>
{CSS}
</style>
</head>
<body>
<header><div class="wrap">
<a class="brand" href="{page.href('home')}">{LOGO}{C.APP_NAME}</a>
<nav aria-label="Site">{nav_link('home', 'Home')}{nav_link('support', 'Support')}\
{nav_link('privacy', 'Privacy')}{nav_link('terms', 'Terms')}</nav>
</div></header>
<main><div class="wrap">
{body.strip()}
</div></main>
<footer><div class="wrap">
<span>&copy; {C.YEAR} {C.PUBLISHER}</span>
<a href="{page.href('support')}">Support</a>
<a href="{page.href('privacy')}">Privacy</a>
<a href="{page.href('terms')}">Terms</a>
<a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>
</div></footer>
</body>
</html>
"""


def build_home(base: str) -> str:
    page = page_for("")
    h = C.HOME
    parts = [
        f'<p class="eyebrow">{h["eyebrow"]}</p>',
        f'<h1>{h["h1"]}</h1>',
        f'<p class="lede">{h["lede"]}</p>',
        f'<p class="status">{page.fill(h["status"])}</p>',
    ]
    for s in h["sections"]:
        parts.append(f'<section id="{s["id"]}">\n<h2>{s["h2"]}</h2>')
        parts += [f"<p>{page.fill(p)}</p>" for p in s.get("body", [])]
        if "list" in s:
            parts.append("<ul>" + "".join(f"<li>{i}</li>" for i in s["list"]) + "</ul>")
        if "columns" in s:
            parts.append('<div class="cols">')
            for col in s["columns"]:
                items = "".join(f"<li>{i}</li>" for i in col["items"])
                parts.append(f'<div class="card"><h3>{col["h3"]}</h3><ul>{items}</ul></div>')
            parts.append("</div>")
        parts.append("</section>")
    return layout(page, title=h["title"], desc=h["desc"], body="\n".join(parts),
                  current="home", canonical=base)


def build_support(base: str) -> str:
    page = page_for("support/")
    s = C.SUPPORT
    faq = "\n".join(f"<dt>{q}</dt>\n<dd>{page.fill(a)}</dd>" for q, a in s["faq"])
    body = f"""
<p class="eyebrow">{s["eyebrow"]}</p>
<h1>{s["h1"]}</h1>
<p class="lede">{page.fill(s["lede"])}</p>
<dl>
{faq}
</dl>
"""
    return layout(page, title=s["title"], desc=s["desc"], body=body, current="support",
                  canonical=base + "support/")


def build_legal(kind: str, cache: Path) -> tuple[str, bool]:
    """Returns the page and whether it is mirrored (True) or a placeholder (False)."""
    page = page_for(f"{kind}/")
    meta = C.LEGAL[kind]
    source_short = meta["source"].removeprefix("https://").rstrip("/")
    cached = cache / f"{kind}.html"
    if cached.exists():
        note = C.LEGAL_MIRROR_NOTE.format(source=meta["source"], source_short=source_short)
        body = f"""
<div class="legal">
{cached.read_text(encoding="utf-8").strip()}
<p class="note">{note}</p>
</div>
"""
        # The hub owns this document: point search engines there, keep it out of our sitemap.
        return layout(page, title=meta["title"], desc=meta["desc"], body=body, current=kind,
                      canonical=meta["source"]), True

    pending = C.LEGAL_PENDING.format(label=meta["label"], source=meta["source"],
                                     source_short=source_short, email="{email}")
    body = f"""
<p class="eyebrow">Legal</p>
<h1>{meta["label"]}</h1>
<p class="lede">{page.fill(pending)}</p>
"""
    return layout(page, title=meta["title"], desc=meta["desc"], body=body, current=kind,
                  canonical=None, noindex=True), False


def build_404(base: str) -> str:
    page = page_for("", absolute=base)
    n = C.NOT_FOUND
    body = f"""
<h1>{n["h1"]}</h1>
<p class="lede">{page.fill(n["lede"])}</p>
"""
    return layout(page, title=n["title"], desc=n["desc"], body=body, current=None,
                  canonical=None, noindex=True)


def render(cache: Path = CACHE, domain: str | None = C.CUSTOM_DOMAIN) -> dict[str, str]:
    """The whole site as {output path relative to website/: file content}."""
    base = base_url(domain)
    files = {
        "index.html": build_home(base),
        "support/index.html": build_support(base),
        "404.html": build_404(base),
        ".nojekyll": "",
    }
    indexed = ["", "support/"]
    for kind in C.LEGAL:
        files[f"{kind}/index.html"], _ = build_legal(kind, cache)
    urls = "".join(f"  <url><loc>{base}{p}</loc></url>\n" for p in indexed)
    files["sitemap.xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}</urlset>\n")
    files["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n"
    if domain:
        files["CNAME"] = domain + "\n"
    return files


def stale(files: dict[str, str], root: Path = ROOT) -> list[str]:
    """Output paths whose file on disk differs from `files`, plus a CNAME left behind."""
    out = [p for p, text in files.items()
           if not (root / p).exists() or (root / p).read_text(encoding="utf-8") != text]
    if "CNAME" not in files and (root / "CNAME").exists():
        out.append("CNAME")
    return out


def write(files: dict[str, str], root: Path = ROOT) -> None:
    for path, text in files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    if "CNAME" not in files:
        (root / "CNAME").unlink(missing_ok=True)


def extract_article(page_html: str, source: str) -> str:
    """The current-document article of a legal.neuera.app page, made safe to mirror."""
    m = ARTICLE_RE.search(page_html)
    if not m:
        # Fail loudly. A silently empty legal page is worse than a failed sync.
        raise SystemExit(f"sync_legal: no current-document article at {source}")
    body = m.group(0)
    # The mirrored fragment must carry no behaviour of its own.
    body = re.sub(r"<script[\s\S]*?</script>", "", body, flags=re.I)
    body = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", body, flags=re.I)
    return re.sub(r'\b(href|src)="([^"]*)"',
                  lambda m: f'{m.group(1)}="{_mirror_url(m.group(2), source)}"', body)


def _mirror_url(url: str, source: str) -> str:
    """Resolves a link in a hub document for its mirrored copy: cross-references between
    the two documents stay on this site; everything else (version history, the hub's other
    pages) points at the hub, the only place it exists."""
    if url.startswith(("#", "mailto:")):
        return url
    absolute, fragment = urldefrag(urljoin(source, url))
    for kind, meta in C.LEGAL.items():
        if absolute in (meta["source"], meta["source"] + "index.html"):
            return f"../{kind}/" + (f"#{fragment}" if fragment else "")
    return absolute + (f"#{fragment}" if fragment else "")


def sync_legal(cache: Path = CACHE) -> None:
    import urllib.error
    import urllib.request

    cache.mkdir(parents=True, exist_ok=True)
    for kind, meta in C.LEGAL.items():
        req = urllib.request.Request(meta["source"],
                                     headers={"User-Agent": "ledger.salon build"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                page_html = r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            raise SystemExit(f"sync_legal: {meta['source']} returned {e.code}") from e
        body = extract_article(page_html, meta["source"])
        (cache / f"{kind}.html").write_text(body + "\n", encoding="utf-8")
        print(f"  synced {kind} from {meta['source']} ({len(body):,} bytes)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if the output is stale")
    ap.add_argument("--sync-legal", action="store_true",
                    help="re-fetch privacy and terms from legal.neuera.app first")
    args = ap.parse_args(argv)

    if args.sync_legal:
        sync_legal()
    files = render()
    if args.check:
        out = stale(files)
        if out:
            print("website is stale; run: python3 website/site/build.py", file=sys.stderr)
            for p in out:
                print(f"  {p}", file=sys.stderr)
            return 1
        print(f"website up to date ({len(files)} files)")
        return 0
    write(files)
    print(f"wrote {len(files)} files to {ROOT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
