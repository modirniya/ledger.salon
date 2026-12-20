#!/usr/bin/env python3
"""Builds the Chairtab website into website/ from content.py. Stdlib only.

    python3 site/build.py               write the site
    python3 site/build.py --check       exit 1 if the committed output is stale
    python3 site/build.py --sync-legal  re-fetch privacy and terms from legal.neuera.app

Links between pages are relative, so the same output works at the GitHub Pages
project URL today and at the custom domain later (CUSTOM_DOMAIN in content.py).

The builder writes every text file of the site: the pages, assets/site.css, the
favicon SVG, the web manifest, sitemap.xml, robots.txt and CNAME. The binary assets
under assets/ (fonts, app screens, PNG icons) are committed as they are; they come
from site/screens.py and tool/make_icons.py --website. Pages load nothing from any
other host unless ANALYTICS is set.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import struct
import sys
from pathlib import Path
from urllib.parse import quote, urldefrag, urljoin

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
    "about": ("about/", "about page"),
    "support": ("support/", "support page"),
    "delete": ("delete-account/", "Delete your account page"),
    "privacy": ("privacy/", "Privacy Policy"),
    "terms": ("terms/", "Terms of Use"),
}
PAGES.update({name: (p["path"], p["link"]) for name, p in C.FEATURE_PAGES.items()})

# Pages in the sitemap, in order (privacy and terms belong to the legal hub).
INDEXED = ["home", *C.FEATURE_PAGES, "about", "support", "delete"]


def png_size(path: Path) -> tuple[int, int]:
    """Width and height from a PNG's IHDR chunk (stdlib only)."""
    return struct.unpack(">II", path.read_bytes()[16:24])


SHARE_IMAGE = ("assets/icons/share.png", 1200, 630)
PINK = "#b4436c"
PAPER = "#fbf7f3"
NIGHT = "#151012"

CSS = """
@font-face{font-family:"Fraunces";font-style:normal;font-weight:600;font-display:swap;
src:url(fonts/fraunces-600.woff2) format("woff2")}
@font-face{font-family:"Fraunces";font-style:italic;font-weight:500;font-display:swap;
src:url(fonts/fraunces-500-italic.woff2) format("woff2")}
@font-face{font-family:"Inter";font-style:normal;font-weight:100 900;font-display:swap;
src:url(fonts/inter-variable.woff2) format("woff2")}
:root{--paper:#fbf7f3;--paper-2:#f4ebe5;--card:#fffdfb;--ink:#211a1d;--ink-2:#463b40;
--muted:#6c5f64;--line:#e8ddd6;--line-2:#d8c9c1;--brand:#b4436c;--brand-ink:#9a3459;
--brand-soft:#f7e3ea;--on-brand:#fff;--stub:#fffaf3;--rule:#e9d9cf;--margin:#e6a3b8;
--shadow:0 1px 2px rgba(70,20,40,.06),0 18px 40px -18px rgba(70,20,40,.28);
--serif:"Fraunces",ui-serif,Georgia,"Times New Roman",serif;
--sans:"Inter",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
--max:72rem;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--paper:#151012;--paper-2:#1b1417;--card:#211a1d;
--ink:#f4ecee;--ink-2:#dccfd3;--muted:#ad9fa4;--line:#30262a;--line-2:#43363b;
--brand:#e7799f;--brand-ink:#f09bb9;--brand-soft:#3a2029;--on-brand:#1a0d12;--stub:#241c1f;
--rule:#3a2e33;--margin:#7d3a52;
--shadow:0 1px 2px rgba(0,0,0,.4),0 18px 40px -18px rgba(0,0,0,.7);color-scheme:dark}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 var(--sans);
font-feature-settings:"cv11","ss01";-webkit-font-smoothing:antialiased}
img{max-width:100%;height:auto}
a{color:var(--brand-ink);text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:3px solid var(--brand);outline-offset:3px;border-radius:6px}
.skip{position:absolute;left:12px;top:-60px;background:var(--ink);color:var(--paper);
padding:12px 16px;border-radius:10px;z-index:10;text-decoration:none}
.skip:focus{top:12px}
.wrap{max-width:var(--max);margin:0 auto;padding:0 20px}
.narrow{max-width:44rem}
h1,h2,h3{font-family:var(--serif);font-weight:600;letter-spacing:-.015em;color:var(--ink);
text-wrap:balance}
h1{font-size:clamp(40px,6.2vw,64px);line-height:1.04;margin:0 0 22px}
h2{font-size:clamp(30px,4.4vw,44px);line-height:1.1;margin:0 0 18px}
h3{font-size:21px;line-height:1.25;margin:0 0 8px}
h1 em,h2 em{font-style:italic;font-weight:500;color:var(--brand-ink)}
p{margin:0 0 16px}
.eyebrow{display:inline-flex;align-items:center;gap:10px;margin:0 0 18px;color:var(--brand-ink);
font:600 13px/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase}
.eyebrow:before{content:"";width:22px;height:2px;background:currentColor;border-radius:2px}
.lede{font-size:clamp(18px,2.1vw,21px);line-height:1.6;color:var(--ink-2);margin:0 0 30px;
max-width:36rem}
/* header */
.site-head{position:sticky;top:0;z-index:5;
background:color-mix(in srgb,var(--paper) 88%,transparent);
-webkit-backdrop-filter:saturate(1.4) blur(14px);backdrop-filter:saturate(1.4) blur(14px);
border-bottom:1px solid var(--line)}
.site-head .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:0 28px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:11px;min-height:48px;margin-right:auto;
font:600 21px/1 var(--serif);letter-spacing:-.01em;color:var(--ink);text-decoration:none}
.brand svg{width:30px;height:30px;flex:none}
.nav{display:flex;align-items:center;gap:2px 22px;font-size:15.5px;font-weight:500}
.nav a{display:inline-flex;align-items:center;min-height:48px;color:var(--ink-2);
text-decoration:none}
.nav a:hover,.nav a[aria-current]{color:var(--brand-ink)}
.nav a[aria-current]{text-decoration:underline;text-decoration-thickness:2px}
@media (max-width:759px){.nav{order:3;width:100%;justify-content:space-between;
border-top:1px solid var(--line)}.site-head .head-cta{min-height:48px;
padding:0 16px;font-size:15px;margin:12px 0}}
/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;
padding:0 26px;border-radius:999px;background:var(--brand);color:var(--on-brand);
font:600 16.5px/1 var(--sans);text-decoration:none;border:1px solid transparent;
box-shadow:0 1px 0 rgba(255,255,255,.25) inset,0 10px 24px -12px rgba(180,67,108,.8);
transition:transform .15s ease,box-shadow .15s ease}
.btn:hover{transform:translateY(-1px);box-shadow:0 1px 0 rgba(255,255,255,.25) inset,
0 14px 28px -12px rgba(180,67,108,.9)}
.btn svg{width:18px;height:18px}
.btn-ghost{background:transparent;color:var(--ink);border-color:var(--line-2);box-shadow:none}
.btn-ghost:hover{border-color:var(--ink);box-shadow:none}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 22px}
.status{display:flex;gap:10px;align-items:flex-start;font-size:15px;color:var(--muted);
margin:0;max-width:34rem}
.status:before{content:"";flex:none;width:9px;height:9px;margin-top:8px;border-radius:50%;
background:var(--brand);box-shadow:0 0 0 4px var(--brand-soft)}
/* hero */
.hero{padding:clamp(40px,7vw,96px) 0 clamp(48px,7vw,104px);overflow:hidden}
.hero .wrap{display:grid;gap:56px;align-items:center}
@media (min-width:960px){.hero .wrap{grid-template-columns:1.05fr .95fr}}
.stage{position:relative;display:flex;justify-content:center;align-items:flex-end;
min-height:clamp(360px,62vw,660px);padding:28px 0 0}
.stage:before{content:"";position:absolute;inset:7% 3% 0;border-radius:30px;
background:linear-gradient(160deg,var(--brand-soft),color-mix(in srgb,var(--brand-soft) 30%,
var(--paper)))}
.stage:after{content:"";position:absolute;left:calc(3% + 26px);right:calc(3% + 26px);
top:calc(7% + 18px);height:8px;background:radial-gradient(circle,var(--paper) 3.2px,
transparent 3.7px) 0 0/16px 8px repeat-x;opacity:.9}
.stage .phone{position:relative}
.stage .phone.back{--w:clamp(150px,31vw,300px);transform:rotate(-5deg) translate(14%,-8%);
z-index:1}
.stage .phone.front{--w:clamp(160px,34vw,326px);transform:rotate(3deg) translate(-12%,4%);
z-index:2}
.stage.solo{align-items:center;padding:40px 0}
.stage .phone.solo{--w:clamp(220px,58vw,300px);transform:rotate(2deg);z-index:2}
.tag{position:absolute;z-index:3;top:-14px;left:50%;transform:translateX(-50%);white-space:nowrap;
background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:999px;
padding:5px 12px;font:600 12.5px/1.2 var(--sans);letter-spacing:.02em;box-shadow:var(--shadow)}
.phone{--w:280px;width:var(--w);flex:none;padding:calc(var(--w)*.035);border-radius:calc(var(--w)*.13);
background:#1b1416;box-shadow:0 2px 0 rgba(255,255,255,.08) inset,0 40px 60px -30px
rgba(70,20,40,.55),0 12px 24px -12px rgba(70,20,40,.35);margin:0}
.phone img{display:block;width:100%;border-radius:calc(var(--w)*.1);background:#fff6f5}
.shot-note{margin:16px 0 0;text-align:center;font-size:13.5px;color:var(--muted)}
/* sections */
.band-paper{background:var(--paper-2);border-block:1px solid var(--line)}
section.block{padding:clamp(60px,8vw,100px) 0}
.split{display:grid;gap:48px;align-items:center}
@media (min-width:900px){.split{grid-template-columns:1fr 1fr}.split.rev>:first-child{order:2}}
.split .phone{--w:clamp(220px,62vw,300px);margin:0 auto}
.head{max-width:40rem;margin:0 0 44px}
/* the paper ticket */
.stub{position:relative;background:var(--stub);border-radius:6px;padding:26px 26px 22px 46px;
box-shadow:var(--shadow);width:calc(100% - 12px);max-width:30rem;margin:0 auto;transform:rotate(-1.5deg);
background-image:linear-gradient(transparent 39px,var(--rule) 39px,var(--rule) 40px);
background-size:100% 40px;background-position:0 26px;
font:500 italic clamp(20px,2.4vw,25px)/40px var(--serif);color:var(--ink-2)}
.stub:before{content:"";position:absolute;left:30px;top:0;bottom:0;width:2px;
background:var(--margin)}
.stub:after{content:"";position:absolute;left:0;right:0;top:-7px;height:14px;
background:radial-gradient(circle at 7px 7px,var(--paper-2) 5px,transparent 5.5px) 0 0/16px 14px}
.stub .row{display:flex;justify-content:space-between;gap:12px}
.stub .no{font:600 13px/40px var(--sans);letter-spacing:.12em;text-transform:uppercase;
color:var(--muted);font-style:normal}
.stub s{text-decoration-color:var(--brand);text-decoration-thickness:2px}
.stub .q{color:var(--brand-ink);font-style:normal;font-weight:600}
/* steps */
.steps{list-style:none;margin:0;padding:0;display:grid;gap:18px;counter-reset:s}
@media (min-width:860px){.steps.row3{grid-template-columns:repeat(3,1fr)}}
.steps>li{counter-increment:s;position:relative;background:var(--card);border:1px solid
var(--line);border-radius:18px;padding:26px 26px 24px;box-shadow:var(--shadow)}
.steps>li:before{content:counter(s,decimal-leading-zero);display:block;margin:0 0 14px;
font:600 40px/1 var(--serif);color:var(--brand)}
.steps.row3>li{-webkit-mask:radial-gradient(circle 11px at 0 50%,transparent 98%,#000) left/51% 100%
no-repeat,radial-gradient(circle 11px at 100% 50%,transparent 98%,#000) right/51% 100% no-repeat;
mask:radial-gradient(circle 11px at 0 50%,transparent 98%,#000) left/51% 100% no-repeat,
radial-gradient(circle 11px at 100% 50%,transparent 98%,#000) right/51% 100% no-repeat}
.steps h3{margin-bottom:6px}
.steps p{margin:0;color:var(--ink-2)}
ol.flow{list-style:none;margin:0 0 18px;padding:0;counter-reset:s}
ol.flow>li{counter-increment:s;position:relative;padding:0 0 18px 52px}
ol.flow>li:before{content:counter(s);position:absolute;left:0;top:-2px;width:34px;height:34px;
border-radius:50%;display:grid;place-items:center;background:var(--brand-soft);
color:var(--brand-ink);font:600 16px/1 var(--serif)}
/* features */
.grid{display:grid;gap:18px}
@media (min-width:700px){.grid{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1020px){.grid{grid-template-columns:repeat(3,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:26px}
.card p{margin:0;color:var(--ink-2)}
.ico{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;margin:0 0 18px;
background:var(--brand-soft);color:var(--brand-ink)}
.ico svg{width:24px;height:24px}
/* salon types */
.types{list-style:none;margin:0 0 26px;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.types li>*{display:inline-flex;gap:8px;min-height:48px;align-items:center;
padding:0 18px;border:1px solid var(--line-2);border-radius:999px;background:var(--card);
color:var(--ink);text-decoration:none;font-weight:600;font-size:15.5px}
.types li>* span{font-weight:400;color:var(--muted)}
.types a:hover{border-color:var(--brand);color:var(--brand-ink)}
.types a:after{content:"\\2192";color:var(--brand-ink)}
/* scope */
.nots{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.nots li{display:flex;gap:16px;padding:16px 0;border-bottom:1px solid var(--line);color:var(--ink-2)}
.nots li:before{content:"\\00d7";flex:none;width:28px;height:28px;border-radius:50%;
display:grid;place-items:center;background:var(--paper-2);border:1px solid var(--line);
color:var(--muted);font:500 18px/1 var(--sans)}
.ticks{list-style:none;margin:0 0 18px;padding:0}
.ticks li{position:relative;padding:0 0 12px 34px}
.ticks li:before{content:"";position:absolute;left:4px;top:7px;width:13px;height:7px;
border-left:2.5px solid var(--brand);border-bottom:2.5px solid var(--brand);transform:rotate(-45deg)}
/* menu ticket */
.menu{background:var(--stub);border-radius:8px;box-shadow:var(--shadow);padding:24px 26px;
max-width:26rem;margin:0 auto;font-size:15.5px}
.menu h3{font:600 12.5px/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;
color:var(--muted);margin:18px 0 6px}
.menu h3:first-child{margin-top:0}
.menu ul{list-style:none;margin:0;padding:0}
.menu li{display:flex;gap:10px;align-items:baseline;padding:3px 0}
.menu li:after{content:"";order:1;flex:1;border-bottom:1px dotted var(--line-2)}
.menu li b{order:2;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.menu li b i{font-style:normal;font-weight:400;color:var(--muted);font-size:13.5px}
.menu .note{margin:14px 0 0;font-size:13.5px;color:var(--muted)}
/* faq */
.faq{display:grid;gap:0 48px}
@media (min-width:860px){.faq{grid-template-columns:1fr 1fr}}
.faq div{padding:22px 0;border-top:1px solid var(--line)}
.faq h3{font-size:19px;margin:0 0 8px}
.faq p{margin:0;color:var(--ink-2)}
/* call to action band */
.band{position:relative;overflow:hidden;border-radius:28px;padding:clamp(36px,6vw,72px);
background:linear-gradient(150deg,#c4527a,#a8385f);color:#fff;
margin:0 auto clamp(64px,9vw,112px)}
.band:after{content:"";position:absolute;right:-60px;top:-60px;width:260px;height:300px;
border-radius:22px;background:rgba(255,255,255,.08);transform:rotate(14deg)}
.band h2{color:#fff;max-width:30rem}
.band p{max-width:34rem;color:#fff;opacity:.92;font-size:18px}
.band .btn{background:#fff;color:#8f2f53;box-shadow:0 12px 26px -14px rgba(0,0,0,.6)}
.band .actions{margin:26px 0 0;position:relative;z-index:1}
/* prose pages */
.page-head{padding:clamp(40px,6vw,80px) 0 8px}
.page-head h1{font-size:clamp(36px,6vw,56px)}
.prose{padding-bottom:64px}
.prose h2{font-size:clamp(26px,3.4vw,32px);margin:48px 0 12px}
.prose li+li{margin-top:8px}
dl.qa dt{font:600 20px/1.3 var(--serif);margin:34px 0 8px}
dl.qa dd{margin:0;color:var(--ink-2)}
.note{color:var(--muted);font-size:15px;border-top:1px solid var(--line);padding-top:16px;
margin-top:32px}
.spacer{height:clamp(48px,7vw,88px)}
.legal h1{font-size:34px}
.legal h2{font-size:24px}
/* footer */
.site-foot{border-top:1px solid var(--line);background:var(--paper-2);font-size:15px}
.site-foot .wrap{display:grid;gap:32px;padding-top:48px;padding-bottom:40px}
@media (min-width:860px){.site-foot .wrap{grid-template-columns:1.4fr 1fr 1fr 1fr}}
.site-foot h2{font:600 12.5px/1.2 var(--sans);letter-spacing:.12em;text-transform:uppercase;
color:var(--muted);margin:0 0 6px}
.site-foot ul{list-style:none;margin:0;padding:0}
.site-foot li a{display:inline-flex;align-items:center;min-height:48px;min-width:48px;color:var(--ink-2);
text-decoration:none}
.site-foot li a:hover{color:var(--brand-ink);text-decoration:underline}
.site-foot .about p{color:var(--muted);max-width:22rem}
.site-foot .about a{display:inline-flex;align-items:center;min-height:48px}
.fine{grid-column:1/-1;border-top:1px solid var(--line);padding-top:20px;color:var(--muted);
font-size:14px}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
""".strip()

LOGO = (
    '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="2" y="2" width="28" height="28" '
    f'rx="8" fill="{PINK}"/><rect x="9" y="7" width="14" height="18" rx="3" fill="#fff"/>'
    f'<path d="M12.2 12.3h7.6M12.2 15.8h7.6M12.2 19.3h4.4" stroke="{PINK}" stroke-width="1.7" '
    'stroke-linecap="round"/></svg>'
)

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    f'<rect width="32" height="32" rx="7" fill="{PINK}"/>'
    '<rect x="8.5" y="6" width="15" height="20" rx="3.2" fill="#fff"/>'
    f'<path d="M12 12h8M12 16h8M12 20h4.6" stroke="{PINK}" stroke-width="2" '
    'stroke-linecap="round"/></svg>\n'
)

# 24 x 24 line icons for the feature cards.
ICONS = {
    "phone": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>',
    "offline": '<path d="M3 3l18 18"/><path d="M8.5 8.6A7 7 0 0 0 5.5 18h11"/>'
               '<path d="M11 6.1A7 7 0 0 1 18.4 13a3.5 3.5 0 0 1 1.9 4.2"/>',
    "tip": '<circle cx="9" cy="9" r="5.5"/><path d="M14.5 7.5a5.5 5.5 0 1 1-6 9"/>'
           '<path d="M9 6.8v4.4M7.4 9h3.2"/>',
    "history": '<path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><path d="M3.5 3.5v3.5H7"/>'
               '<path d="M12 7.5V12l3 2"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/>'
            '<path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "register": '<rect x="2.5" y="5.5" width="19" height="13" rx="2.5"/><path d="M2.5 10h19"/>'
                '<path d="M6.5 14.5h4"/>',
}
ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
         '<path d="M5 12h14M13 6l6 6-6 6"/></svg>')


def base_url(domain: str | None) -> str:
    return f"https://{domain}/" if domain else C.PAGES_URL


def cta_href() -> str:
    """Where the pilot request goes: the hosted form, or an email with a prepared subject."""
    if C.CTA_URL:
        return C.CTA_URL
    return (f"mailto:{C.CONTACT_EMAIL}?subject={quote(C.CTA_SUBJECT)}"
            f"&body={quote(C.CTA_BODY)}")


class Page:
    """Links from one page: `prefix` turns a site path into a link from where it sits."""

    def __init__(self, prefix: str):
        self.prefix = prefix

    def href(self, name: str) -> str:
        return self.prefix + (PAGES[name][0] or "")

    def asset(self, path: str) -> str:
        return self.prefix + path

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


def json_ld(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{text}</script>'


def faq_ld(page: Page, faq: list[tuple[str, str]]) -> dict:
    def plain(t: str) -> str:
        return html.unescape(re.sub(r"<[^>]+>", "", page.fill(t)))
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": plain(q),
                            "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                           for q, a in faq]}


# The company, as one node shared by every NeuEra site (defined on legal.neuera.app).
PUBLISHER_ID = "https://legal.neuera.app/#organization"


def crumb_ld(base: str, path: str, name: str) -> dict:
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": C.APP_NAME, "item": base},
                {"@type": "ListItem", "position": 2, "name": name, "item": base + path}]}


def home_ld(base: str) -> dict:
    org = {"@type": "Organization", "@id": PUBLISHER_ID, "name": C.PUBLISHER,
           "url": "https://legal.neuera.app/", "email": C.CONTACT_EMAIL}
    site = {"@type": "WebSite", "@id": base + "#website", "url": base, "name": C.APP_NAME,
            "publisher": {"@id": PUBLISHER_ID}}
    # No price and no rating: there are none yet.
    app = {"@type": "SoftwareApplication", "name": C.APP_NAME, "url": base,
           "applicationCategory": "BusinessApplication", "operatingSystem": "iOS, Android",
           "description": C.HOME["desc"], "image": base + SHARE_IMAGE[0],
           "publisher": {"@id": PUBLISHER_ID}}
    return {"@context": "https://schema.org", "@graph": [org, site, app]}


def layout(page: Page, *, base: str, title: str, desc: str, body: str, current: str | None,
           canonical: str | None, noindex: bool = False, ld: list[dict] = (),
           verify: bool = False) -> str:
    def nav_link(name: str, label: str) -> str:
        here = ' aria-current="page"' if name == current else ""
        return f'<a href="{page.href(name)}"{here}>{label}</a>'

    esc = html.escape
    head = []
    if canonical:
        head.append(f'<link rel="canonical" href="{canonical}">')
        head.append(f'<meta property="og:url" content="{canonical}">')
    if noindex:
        head.append('<meta name="robots" content="noindex">')
    if verify and C.SEARCH_CONSOLE_VERIFICATION:
        head.append(f'<meta name="google-site-verification" '
                    f'content="{esc(C.SEARCH_CONSOLE_VERIFICATION)}">')
    if C.ANALYTICS:
        head.append(f'<script defer data-domain="{esc(C.ANALYTICS["domain"])}" '
                    f'src="{esc(C.ANALYTICS["src"])}"></script>')
    head += [json_ld(d) for d in ld]
    image = base + SHARE_IMAGE[0]
    def label(name: str) -> str:
        p = C.FEATURE_PAGES.get(name)
        return html.escape(p["nav"]) if p else C.FOOTER_LABELS[name]

    cols = "\n".join(
        f'<nav aria-label="{h}"><h2>{h}</h2><ul>'
        + "".join(f'<li><a href="{page.href(n)}">{label(n)}</a></li>' for n in names)
        + "</ul></nav>" for h, names in C.FOOTER)
    extra = ("\n" + "\n".join(head)) if head else ""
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
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="{SHARE_IMAGE[1]}">
<meta property="og:image:height" content="{SHARE_IMAGE[2]}">
<meta property="og:image:alt" content="{esc(C.SHARE_ALT)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{image}">
<meta name="theme-color" content="{PAPER}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{NIGHT}" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{page.asset('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{page.asset('assets/icons/favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{page.asset('assets/icons/apple-touch-icon.png')}">
<link rel="manifest" href="{page.asset('site.webmanifest')}">
<link rel="preload" href="{page.asset('assets/fonts/fraunces-600.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{page.asset('assets/site.css')}">{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="wrap">
<a class="brand" href="{page.href('home')}">{LOGO}{C.APP_NAME}</a>
<nav class="nav" aria-label="Site">{"".join(nav_link(n, label(n)) for n in C.NAV)}</nav>
<a class="btn head-cta" href="{page.href('early')}">{C.CTA['label']}</a>
</div></header>
<main id="main">
{body.strip()}
</main>
<footer class="site-foot"><div class="wrap">
<div class="about">
<a class="brand" href="{page.href('home')}">{LOGO}{C.APP_NAME}</a>
<p>{C.FOOTER_TAGLINE.format(publisher=C.PUBLISHER)}</p>
<a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>
</div>
{cols}
<p class="fine">&copy; {C.YEAR} {C.PUBLISHER}. {C.STATUS}</p>
</div></footer>
</body>
</html>
"""


# --- components -------------------------------------------------------------------------

def phone(page: Page, name: str, cls: str = "", tag: str = "", eager: bool = False) -> str:
    """An app screen in a phone body. `tag` labels whose phone it is; `eager` is for the
    largest image above the fold (the hero's front phone), loaded first."""
    src = page.asset(f"assets/screens/{name}.png")
    w, h = png_size(ROOT / "assets/screens" / f"{name}.png")
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    label = f'<span class="tag">{tag}</span>' if tag else ""
    return (f'<figure class="{" ".join(["phone", cls]).strip()}">{label}'
            f'<img src="{src}" width="{w}" height="{h}" alt="{html.escape(C.SCREENS[name])}" '
            f'decoding="async" {loading}></figure>')


def eyebrow(text: str) -> str:
    return f'<p class="eyebrow">{text}</p>'


def paras(page: Page, items: list[str], cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return "".join(f"<p{c}>{page.fill(p)}</p>" for p in items)


def ticks(page: Page, items: list[str]) -> str:
    return '<ul class="ticks">' + "".join(f"<li>{page.fill(i)}</li>" for i in items) + "</ul>"


def flow(page: Page, items: list[str]) -> str:
    return '<ol class="flow">' + "".join(f"<li>{page.fill(i)}</li>" for i in items) + "</ol>"


def faq_block(page: Page, faq: list[tuple[str, str]]) -> str:
    return ('<div class="faq">'
            + "".join(f"<div><h3>{q}</h3><p>{page.fill(a)}</p></div>" for q, a in faq)
            + "</div>")


def cta_link(page: Page) -> str:
    """The button that leads to the pilot page."""
    return f'<a class="btn" href="{page.href("early")}">{C.CTA["label"]}{ARROW}</a>'


def cta_send() -> str:
    """The link that actually sends the pilot request (mailto or the hosted form)."""
    label = C.CTA["send_form"] if C.CTA_URL else C.CTA["send"]
    event = ""
    if C.ANALYTICS and C.ANALYTICS.get("cta_event"):
        event = " plausible-event-name=" + C.ANALYTICS["cta_event"].replace(" ", "+")
    return (f'<a class="btn{event}" '
            f'href="{html.escape(cta_href())}">{label}{ARROW}</a>')


def band(page: Page, h2: str | None = None, body: str | None = None, send: bool = False) -> str:
    """The closing call to action; by default the home page's, leading to the pilot page."""
    h2, body = h2 or C.HOME["band"]["h2"], body or C.HOME["band"]["body"]
    button = cta_send() if send else cta_link(page)
    return f"""<div class="wrap"><section class="band" aria-labelledby="band-h">
<h2 id="band-h">{h2}</h2>
<p>{page.fill(body)}</p>
<div class="actions">{button}</div>
</section></div>"""


def starter_menu_html(kind: str) -> str:
    groups: dict[str, list] = {}
    for name, cat, cents, varies in C.MENUS[kind]:
        groups.setdefault(cat, []).append((name, cents, varies))
    parts = ['<div class="menu" role="group" aria-label="Starter menu">']
    for cat, items in groups.items():
        parts.append(f"<h3>{html.escape(cat)}</h3><ul>")
        for name, cents, varies in items:
            price = f"${cents // 100}" + (f".{cents % 100:02d}" if cents % 100 else "")
            shown = f"<i>from</i> {price}" if varies else price
            parts.append(f"<li>{html.escape(name)}<b>{shown}</b></li>")
        parts.append("</ul>")
    parts.append(f'<p class="note">{C.MENU_NOTE}</p></div>')
    return "".join(parts)


# --- pages ------------------------------------------------------------------------------

def stub_html(stub: dict) -> str:
    """The illustrated paper ticket: its number line, then (item, amount) rows."""
    head = "".join(f'<span class="no">{t}</span>' for t in stub["head"])
    rows = "".join(f"<div class=\"row\"><span>{a}</span><span>{b}</span></div>"
                   for a, b in stub["rows"])
    return (f'<div class="stub" role="img" aria-label="{html.escape(stub["alt"])}">'
            f'<div class="row">{head}</div>{rows}</div>')


def build_home(base: str) -> str:
    page = page_for("")
    h = C.HOME
    screens = "".join(
        phone(page, name, cls, tag, eager=cls == "front")
        for name, cls, tag in zip(h["hero_screens"], ["back", "front"], h["hero_labels"]))
    pain, steps, feats, salons, scope = (h["pain"], h["steps"], h["features"], h["salons"],
                                         h["scope"])
    step_items = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in steps["items"])
    feat_items = "".join(
        f'<div class="card"><div class="ico"><svg viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{ICONS[i]}</svg></div>'
        f"<h3>{t}</h3><p>{d}</p></div>" for i, t, d in feats["items"])
    types = "".join(
        f'<li><a href="{page.href(p)}">{t} <span>{w}</span></a></li>' if p else
        f"<li><span>{t} <span>{w}</span></span></li>" for t, w, p in salons["types"])
    nots = "".join(f"<li>{i}</li>" for i in scope["list"])
    body = f"""
<section class="hero"><div class="wrap">
<div>
{eyebrow(h["eyebrow"])}
<h1>{h["h1_html"]}</h1>
<p class="lede">{h["lede"]}</p>
<div class="actions">{cta_link(page)}
<a class="btn btn-ghost" href="{page.href('how')}">{h["secondary"]}</a></div>
<p class="status">{C.STATUS}</p>
</div>
<div>
<div class="stage">{screens}</div>
<p class="shot-note">{C.SCREEN_NOTE}</p>
</div>
</div></section>

<section class="block band-paper" id="{pain['id']}" aria-labelledby="{pain['id']}-h"><div class="wrap split">
<div>
{eyebrow(pain["eyebrow"])}
<h2 id="{pain['id']}-h">{pain["h2"]}</h2>
{paras(page, pain["body"], "lede")}
</div>
{stub_html(pain["stub"])}
</div>
</div></section>

<section class="block" id="{steps['id']}" aria-labelledby="{steps['id']}-h"><div class="wrap">
<div class="head">{eyebrow(steps["eyebrow"])}<h2 id="{steps['id']}-h">{steps["h2"]}</h2></div>
<ol class="steps row3">{step_items}</ol>
</div></section>

<section class="block band-paper" id="{feats['id']}" aria-labelledby="{feats['id']}-h"><div class="wrap">
<div class="head">{eyebrow(feats["eyebrow"])}<h2 id="{feats['id']}-h">{feats["h2"]}</h2></div>
<div class="grid">{feat_items}</div>
</div></section>

<section class="block" id="{salons['id']}" aria-labelledby="{salons['id']}-h"><div class="wrap split">
<div>
{eyebrow(salons["eyebrow"])}
<h2 id="{salons['id']}-h">{salons["h2"]}</h2>
{paras(page, salons["body"])}
<ul class="types" aria-label="Types of salon, and what their staff are called by default">{types}</ul>
</div>
{phone(page, salons["screen"])}
</div></section>

<section class="block band-paper" id="{scope['id']}" aria-labelledby="{scope['id']}-h"><div class="wrap split">
<div>
{eyebrow(scope["eyebrow"])}
<h2 id="{scope['id']}-h">{scope["h2"]}</h2>
{paras(page, scope["body"], "lede")}
</div>
<ul class="nots">{nots}</ul>
</div></section>

<section class="block" id="faq" aria-labelledby="faq-h"><div class="wrap">
<div class="head">{eyebrow(h["faq_eyebrow"])}<h2 id="faq-h">{h["faq_h2"]}</h2></div>
{faq_block(page, h["faq"])}
</div></section>

{band(page)}
"""
    return layout(page, base=base, title=h["title"], desc=h["desc"], body=body,
                  current="home", canonical=base,
                  ld=[home_ld(base), faq_ld(page, h["faq"])], verify=True)


def build_feature(name: str, base: str) -> str:
    p = C.FEATURE_PAGES[name]
    page = page_for(p["path"])
    early = p.get("cta_here")
    action = cta_send() if early else cta_link(page)
    parts = [f"""<section class="hero"><div class="wrap">
<div>
{eyebrow(p["eyebrow"])}
<h1>{p["h1"]}</h1>
<p class="lede">{page.fill(p["lede"])}</p>
<div class="actions">{action}</div>
<p class="status">{C.STATUS}</p>
</div>
<div><div class="stage solo">{phone(page, p["screen"], "solo", eager=True)}</div>
<p class="shot-note">{C.SCREEN_NOTE}</p></div>
</div></section>"""]
    for i, s in enumerate(p["sections"]):
        inner = f'<h2 id="{s["id"]}-h">{s["h2"]}</h2>'
        inner += paras(page, s.get("body", []))
        if "steps" in s:
            inner += flow(page, s["steps"])
        if "list" in s:
            inner += ticks(page, s["list"])
        inner += paras(page, s.get("after", []))
        side = ""
        if "screen" in s:
            side = phone(page, s["screen"])
        elif "menu" in s:
            side = starter_menu_html(s["menu"])
        shade = " band-paper" if i % 2 == 0 else ""
        wrap = f"split{' rev' if i % 2 else ''}" if side else "narrow"
        parts.append(f'<section class="block{shade}" id="{s["id"]}" '
                     f'aria-labelledby="{s["id"]}-h"><div class="wrap {wrap}">'
                     f"<div>{inner}</div>{side}</div></section>")
    ld = []
    if p["faq"]:
        parts.append(f'<section class="block" id="faq" aria-labelledby="faq-h"><div class="wrap">'
                     f'<div class="head"><h2 id="faq-h">{C.FAQ_H2}</h2></div>'
                     f"{faq_block(page, p['faq'])}</div></section>")
        ld.append(faq_ld(page, p["faq"]))
    else:
        parts.append('<div class="spacer" aria-hidden="true"></div>')
    if early:
        parts.append(band(page, **C.EARLY_BAND, send=True))
    else:
        parts.append(band(page))
    ld.insert(0, crumb_ld(base, p["path"], p["nav"]))
    return layout(page, base=base, title=p["title"], desc=p["desc"], body="\n".join(parts),
                  current=name, canonical=base + p["path"], ld=ld)


def build_support(base: str) -> str:
    page = page_for("support/")
    s = C.SUPPORT
    faq = "\n".join(f"<dt>{q}</dt>\n<dd>{page.fill(a)}</dd>" for q, a in s["faq"])
    body = f"""
<div class="wrap narrow page-head">
{eyebrow(s["eyebrow"])}
<h1>{s["h1"]}</h1>
<p class="lede">{page.fill(s["lede"])}</p>
</div>
<div class="wrap narrow prose">
<dl class="qa">
{faq}
</dl>
</div>
{band(page)}
"""
    return layout(page, base=base, title=s["title"], desc=s["desc"], body=body,
                  current="support", canonical=base + "support/",
                  ld=[crumb_ld(base, "support/", C.FOOTER_LABELS["support"]),
                      faq_ld(page, s["faq"])])


def build_about(base: str) -> str:
    page = page_for("about/")
    a = C.ABOUT
    parts = [
        '<div class="wrap narrow page-head">',
        eyebrow(a["eyebrow"]),
        f'<h1>{a["h1"]}</h1>',
        f'<p class="lede">{page.fill(a["lede"])}</p>',
        '</div><div class="wrap narrow prose">',
    ]
    for s in a["sections"]:
        parts.append(f'<section id="{s["id"]}">\n<h2>{s["h2"]}</h2>')
        parts += [f"<p>{page.fill(p)}</p>" for p in s["body"]]
        parts.append("</section>")
    parts += ["</div>", band(page)]
    about = {"@context": "https://schema.org", "@type": "AboutPage",
             "url": base + "about/", "name": a["title"], "description": a["desc"],
             "isPartOf": {"@id": base + "#website"}, "publisher": {"@id": PUBLISHER_ID}}
    return layout(page, base=base, title=a["title"], desc=a["desc"], body="\n".join(parts),
                  current="about", canonical=base + "about/",
                  ld=[crumb_ld(base, "about/", C.FOOTER_LABELS["about"]), about])


def build_delete(base: str) -> str:
    """The account-deletion page. Google Play asks every app with accounts for a web
    address that says how to delete one, what goes and what stays."""
    page = page_for("delete-account/")
    d = C.DELETE
    parts = [
        '<div class="wrap narrow page-head">',
        eyebrow(d["eyebrow"]),
        f'<h1>{d["h1"]}</h1>',
        f'<p class="lede">{page.fill(d["lede"])}</p>',
        '</div><div class="wrap narrow prose">',
    ]
    for s in d["sections"]:
        parts.append(f'<section id="{s["id"]}">\n<h2>{s["h2"]}</h2>')
        if "steps" in s:
            parts.append(flow(page, s["steps"]))
        if "list" in s:
            parts.append("<ul>" + "".join(f"<li>{page.fill(i)}</li>" for i in s["list"])
                         + "</ul>")
        parts += [f"<p>{page.fill(p)}</p>" for p in s.get("body", [])]
        parts.append("</section>")
    parts.append("</div>")
    return layout(page, base=base, title=d["title"], desc=d["desc"], body="\n".join(parts),
                  current="delete", canonical=base + "delete-account/",
                  ld=[crumb_ld(base, "delete-account/", C.FOOTER_LABELS["delete"])])


def build_legal(kind: str, cache: Path, base: str) -> tuple[str, bool]:
    """Returns the page and whether it is mirrored (True) or a placeholder (False)."""
    page = page_for(f"{kind}/")
    meta = C.LEGAL[kind]
    source_short = meta["source"].removeprefix("https://").rstrip("/")
    cached = cache / f"{kind}.html"
    if cached.exists():
        note = C.LEGAL_MIRROR_NOTE.format(source=meta["source"], source_short=source_short)
        body = f"""
<div class="wrap narrow prose legal page-head">
{cached.read_text(encoding="utf-8").strip()}
<p class="note">{note}</p>
</div>
"""
        # The hub owns this document: point search engines there, keep it out of our sitemap.
        return layout(page, base=base, title=meta["title"], desc=meta["desc"], body=body,
                      current=kind, canonical=meta["source"]), True

    pending = C.LEGAL_PENDING.format(label=meta["label"], source=meta["source"],
                                     source_short=source_short, email="{email}")
    body = f"""
<div class="wrap narrow page-head prose">
{eyebrow("Legal")}
<h1>{meta["label"]}</h1>
<p class="lede">{page.fill(pending)}</p>
</div>
"""
    return layout(page, base=base, title=meta["title"], desc=meta["desc"], body=body,
                  current=kind, canonical=None, noindex=True), False


def build_404(base: str) -> str:
    page = page_for("", absolute=base)
    n = C.NOT_FOUND
    body = f"""
<div class="wrap narrow page-head prose">
<h1>{n["h1"]}</h1>
<p class="lede">{page.fill(n["lede"])}</p>
</div>
"""
    return layout(page, base=base, title=n["title"], desc=n["desc"], body=body, current=None,
                  canonical=None, noindex=True)


def manifest() -> str:
    data = {
        "name": C.APP_NAME, "short_name": C.APP_NAME, "start_url": "./",
        "display": "browser", "background_color": PAPER, "theme_color": PINK,
        "icons": [
            {"src": "assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    return json.dumps(data, indent=2) + "\n"


def render(cache: Path = CACHE, domain: str | None = C.CUSTOM_DOMAIN) -> dict[str, str]:
    """The whole site as {output path relative to website/: file content}."""
    base = base_url(domain)
    files = {
        "index.html": build_home(base),
        "about/index.html": build_about(base),
        "support/index.html": build_support(base),
        "delete-account/index.html": build_delete(base),
        "404.html": build_404(base),
        "assets/site.css": CSS + "\n",
        "favicon.svg": FAVICON_SVG,
        "site.webmanifest": manifest(),
        ".nojekyll": "",
    }
    for name, p in C.FEATURE_PAGES.items():
        files[p["path"] + "index.html"] = build_feature(name, base)
    for kind in C.LEGAL:
        files[f"{kind}/index.html"], _ = build_legal(kind, cache, base)
    urls = "".join(f"  <url><loc>{base}{PAGES[n][0]}</loc><lastmod>{C.SITE_UPDATED}"
                   f"</lastmod></url>\n" for n in INDEXED)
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
                                     headers={"User-Agent": "chairtab website build"})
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
