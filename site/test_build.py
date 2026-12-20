"""Tests for the website generator. Run: python3 -m unittest discover -s website/site"""

import html
import json
import posixpath
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote

import build
import content as C

HREF_RE = re.compile(r'\b(?:href|src)="([^"]*)"')
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
REPO = Path(__file__).resolve().parents[2]
SITE = Path(__file__).resolve().parents[1]


def arb() -> dict | None:
    """The app's English strings, or None in a checkout without the app."""
    path = REPO / "lib" / "l10n" / "app_en.arb"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def json_lds(page: str) -> list[dict]:
    return [json.loads(m) for m in LD_RE.findall(page)]


def settings(**values):
    """Temporarily changes settings in content.py."""
    return mock.patch.multiple(C, **values)


ARTICLE = """<html><body><nav>hub nav</nav>
<article class="legal-document current-document"><h1>Privacy Policy</h1>
<p onclick="steal()">We keep tickets.</p><script>alert(1)</script>
<a href="./archive.html">Past versions</a> <a href="/data/">Charter</a>
<a href="../terms/#use">Terms</a> <a href="https://legal.neuera.app/salonledger/privacy/">here</a>
<a href="#s2">Section 2</a> <a href="mailto:hello@neuera.app">mail</a></article>
</body></html>"""


def empty_cache() -> Path:
    return Path(tempfile.mkdtemp())


def resolve(page: str, href: str, base: str) -> str | None:
    """The output path a link lands on, or None for links that leave the site."""
    if href.startswith(base):
        href = "/" + href[len(base):]
    elif href.startswith(("http:", "https:", "mailto:", "data:")):
        return None
    path, _, _ = href.partition("#")
    if not path:
        return page
    if not path.startswith("/"):
        path = posixpath.join("/" + posixpath.dirname(page), path)
    path = posixpath.normpath(path) + ("/" if path.endswith("/") else "")
    path = path.lstrip("/")
    return path + "index.html" if path == "" or path.endswith("/") else path


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.files = build.render(cache=empty_cache(), domain=None)
        self.base = build.base_url(None)

    def html_pages(self):
        return {p: t for p, t in self.files.items() if p.endswith(".html")}

    def test_renders_every_page(self):
        for path in ["index.html", "support/index.html", "delete-account/index.html",
                     "privacy/index.html",
                     *(p["path"] + "index.html" for p in C.FEATURE_PAGES.values()),
                     "assets/site.css", "favicon.svg",
                     "site.webmanifest",
                     "terms/index.html", "404.html", "sitemap.xml", "robots.txt", ".nojekyll"]:
            self.assertIn(path, self.files)
        self.assertNotIn("CNAME", self.files)

    def test_every_page_is_complete(self):
        for path, text in self.html_pages().items():
            with self.subTest(path):
                self.assertIn('<html lang="en">', text)
                self.assertIn('name="viewport"', text)
                self.assertRegex(text, r"<title>[^<]+</title>")
                self.assertRegex(text, r'<meta name="description" content="[^"]+">')
                self.assertEqual(text.count("<h1"), 1)
                self.assertNotIn("{email}", text)
                self.assertNotIn("{page:", text)

    def test_internal_links_resolve(self):
        for page, text in self.html_pages().items():
            for href in HREF_RE.findall(text):
                target = resolve(page, html.unescape(href), self.base)
                if target is None:
                    continue
                with self.subTest(page=page, href=href):
                    # A generated file, or a committed asset (fonts, screens, icons).
                    self.assertTrue(target in self.files or (SITE / target).is_file(), target)
                    if target not in self.files:
                        continue
                    fragment = href.partition("#")[2]
                    if fragment:
                        self.assertIn(f'id="{fragment}"', self.files[target])

    def test_pages_link_relatively_but_404_absolutely(self):
        # Relative links keep the site working under the Pages project path and the domain.
        self.assertIn('href="../support/"', self.files["privacy/index.html"])
        self.assertIn('href="./support/"', self.files["index.html"])
        # 404.html is served at any missing URL, so relative links would break there.
        self.assertIn(f'href="{self.base}support/"', self.files["404.html"])

    def test_sitemap_lists_only_our_indexable_pages(self):
        locs = re.findall(r"<loc>([^<]+)</loc>", self.files["sitemap.xml"])
        paths = ["", *(p["path"] for p in C.FEATURE_PAGES.values()), "about/", "support/",
                 "delete-account/"]
        self.assertEqual(locs, [self.base + p for p in paths])
        self.assertEqual(self.files["sitemap.xml"].count(f"<lastmod>{C.SITE_UPDATED}</lastmod>"),
                         len(paths))
        self.assertIn(f"Sitemap: {self.base}sitemap.xml", self.files["robots.txt"])
        # Every page in it says it is that address and may be indexed.
        for p in paths:
            with self.subTest(p):
                page = self.files[p + "index.html"]
                self.assertIn(f'<link rel="canonical" href="{self.base}{p}">', page)
                self.assertNotIn("noindex", page)

    def test_every_html_page_outside_the_sitemap_is_noindex_or_mirrored(self):
        listed = set(re.findall(r"<loc>([^<]+)</loc>", self.files["sitemap.xml"]))
        for path, text in self.html_pages().items():
            url = self.base + path.removesuffix("index.html")
            if url in listed:
                continue
            with self.subTest(path):
                hub = any(m["source"] in text for m in C.LEGAL.values())
                self.assertTrue("noindex" in text or hub)

    def test_every_page_links_to_account_deletion(self):
        # Store reviewers look for it from any page; the 404 page links absolutely.
        for path, text in self.html_pages().items():
            with self.subTest(path):
                self.assertRegex(text, r'href="[^"]*delete-account/">Delete your account<')

    def test_deletion_page_says_how_what_goes_and_what_stays(self):
        page = self.files["delete-account/index.html"]
        for anchor in ["in-the-app", "by-email", "what-is-deleted", "what-is-kept"]:
            self.assertIn(f'id="{anchor}"', page)
        self.assertIn(C.APP_NAME, page)
        self.assertIn(f'href="mailto:{C.CONTACT_EMAIL}"', page)
        self.assertIn(f'<link rel="canonical" href="{self.base}delete-account/">', page)
        self.assertNotIn("noindex", page)

    def test_app_labels_on_the_site_are_the_apps_own(self):
        # <strong> is reserved for the app's button and tab labels.
        data = arb()
        if data is None:
            self.skipTest("app strings not in this checkout")
        strings = {v for k, v in data.items() if not k.startswith("@") and isinstance(v, str)}
        for path, text in self.html_pages().items():
            if path.startswith(("privacy/", "terms/")):
                continue
            for label in re.findall(r"<strong>(.*?)</strong>", text):
                with self.subTest(path=path, label=label):
                    self.assertIn(html.unescape(label), strings)

    def test_deletion_page_quotes_the_apps_own_labels(self):
        # The steps name buttons; they must be the app's words exactly.
        strings = arb()
        if strings is None:
            self.skipTest("app strings not in this checkout")
        page = self.files["delete-account/index.html"]
        for key in ["tabSalon", "tabReport", "exportCsv", "deleteSalonAndAccount",
                    "deleteForGood", "moreOptions", "deleteAccount", "forgotPassword",
                    "unlinkedTitle"]:
            with self.subTest(key):
                self.assertIn(f"<strong>{strings[key]}</strong>", page)

    def test_about_page_names_the_publisher_and_its_structured_data(self):
        page = self.files["about/index.html"]
        self.assertIn(f'<link rel="canonical" href="{self.base}about/">', page)
        self.assertIn(C.PUBLISHER, page)
        self.assertIn('href="https://legal.neuera.app/"', page)
        self.assertIn(f'href="mailto:{C.CONTACT_EMAIL}"', page)
        lds = json_lds(page)
        types = [d["@type"] for d in lds]
        self.assertIn("BreadcrumbList", types)
        about = next(d for d in lds if d["@type"] == "AboutPage")
        self.assertEqual(about["publisher"], {"@id": build.PUBLISHER_ID})
        self.assertRegex(self.files["index.html"], r'href="[^"]*about/">About<')

    def test_contact_email_is_linked(self):
        self.assertIn(f'href="mailto:{C.CONTACT_EMAIL}"', self.files["support/index.html"])


class HonestyTest(unittest.TestCase):
    """The app isn't public: no store badges, downloads, prices, ratings or users."""

    def test_no_store_or_proof_claims(self):
        files = build.render(cache=empty_cache(), domain=None)
        for path, text in files.items():
            if not path.endswith(".html") or path.startswith(("privacy/", "terms/")):
                continue
            visible = re.sub(r"<[^>]+>", " ", re.sub(r"<script[\s\S]*?</script>", "", text))
            with self.subTest(path):
                # Store names as badges or links (our status line says "app stores").
                self.assertNotRegex(visible, r"App Store|Google Play|Play Store")
                for banned in [r"\bdownload\b", r"\bfree\b",
                               r"\btestimonial", r"\d+\s*(?:\+\s*)?(?:salons|users|customers)\b",
                               r"★", r"/month", r"per month", r"#1"]:
                    self.assertNotRegex(visible, re.compile(banned, re.I))
                self.assertIn("isn't in the app stores yet", visible)

    def test_starter_menu_excerpts_match_the_app(self):
        dart = REPO / "packages/shared/lib/src/starter_menus.dart"
        if not dart.exists():
            self.skipTest("shared package not in this checkout")
        src = dart.read_text(encoding="utf-8")
        blocks = {m.group(1): m.group(2) for m in
                  re.finditer(r"const _(\w+) = \[(.*?)\n\];", src, re.S)}
        entry = re.compile(r"StarterService\(\s*(['\"])(.+?)\1(?:,\s*category:\s*'([^']*)')?"
                           r"(?:,\s*priceCents:\s*(\d+))?(,\s*variablePrice: true)?")
        for kind, items in C.MENUS.items():
            menu = {m.group(2): (m.group(3), int(m.group(4) or 0), bool(m.group(5)))
                    for m in entry.finditer(blocks[kind])}
            for name, cat, cents, varies in items:
                with self.subTest(kind=kind, service=name):
                    self.assertEqual(menu.get(name), (cat, cents, varies))


class NameTest(unittest.TestCase):
    def test_no_page_uses_the_old_name(self):
        # The product's earlier working name must not appear on the site. Only addresses
        # owned elsewhere (the legal hub's /salonledger/ path) may still carry it.
        files = build.render(cache=empty_cache(), domain=None)
        for path, text in files.items():
            with self.subTest(path):
                self.assertNotRegex(text, r"(?i)salon\s+ledger")
                self.assertIn(C.APP_NAME, text) if path.endswith(".html") else None


class AssetsTest(unittest.TestCase):
    def setUp(self):
        self.files = build.render(cache=empty_cache(), domain=None)

    def test_pages_load_nothing_from_other_hosts(self):
        base = build.base_url(None)
        tag_url = re.compile(r'<(?:link|script|img|source|iframe)\b[^>]*?\b(?:href|src)="([^"]*)"')
        for path, text in self.files.items():
            urls = tag_url.findall(text) + re.findall(r"url\(([^)]*)\)", text)
            for url in urls:
                if path.startswith(("privacy/", "terms/")) and 'rel="canonical"' in text and \
                        url.startswith(C.LEGAL_HUB):
                    continue  # the canonical link to the legal hub loads nothing
                with self.subTest(path=path, url=url):
                    self.assertFalse(url.startswith(("http:", "https:", "//")) and
                                     not url.startswith(base), url)

    def test_css_assets_and_font_licences_exist(self):
        for url in re.findall(r"url\(([^)]*)\)", self.files["assets/site.css"]):
            self.assertTrue((SITE / "assets" / url).is_file(), url)
        for name in ["OFL-Fraunces.txt", "OFL-Inter.txt"]:
            text = (SITE / "assets/fonts" / name).read_text(encoding="utf-8")
            self.assertIn("SIL Open Font License", text)

    def test_icons_share_image_and_manifest(self):
        page = self.files["index.html"]
        base = build.base_url(None)
        self.assertIn(f'<meta property="og:image" content="{base}assets/icons/share.png">', page)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', page)
        self.assertIn('rel="apple-touch-icon" href="./assets/icons/apple-touch-icon.png"', page)
        for icon in json.loads(self.files["site.webmanifest"])["icons"]:
            self.assertTrue((SITE / icon["src"]).is_file(), icon["src"])
        self.assertTrue((SITE / "assets/icons/share.png").is_file())

    def test_every_screen_has_alt_text_and_size(self):
        for path, text in self.files.items():
            for img in re.findall(r"<img\b[^>]*>", text):
                with self.subTest(path=path, img=img[:60]):
                    self.assertRegex(img, r'alt="[^"]{20,}"')
                    self.assertRegex(img, r'width="\d+" height="\d+"')


class SettingsTest(unittest.TestCase):
    def test_outside_services_are_off_by_default(self):
        # The domain is the one switch that is on: chairtab.app since 2026-12-18.
        self.assertEqual(C.CUSTOM_DOMAIN, "chairtab.app")
        self.assertIsNone(C.CTA_URL)
        self.assertIsNone(C.ANALYTICS)
        self.assertEqual(C.SEARCH_CONSOLE_VERIFICATION, "")
        files = build.render(cache=empty_cache(), domain=None)
        for path, text in files.items():
            with self.subTest(path):
                self.assertNotRegex(text, r"<script(?![^>]*application/ld\+json)")
                self.assertNotIn("google-site-verification", text)

    def test_cta_defaults_to_an_email_with_a_subject(self):
        files = build.render(cache=empty_cache(), domain=None)
        page = files["early-access/index.html"]
        self.assertIn(f'href="mailto:{C.CONTACT_EMAIL}?subject={quote(C.CTA_SUBJECT)}&amp;body=',
                      page)
        # Every page leads to the pilot page from the header.
        for path in ["index.html", "support/index.html", "nail-salons/index.html"]:
            self.assertRegex(files[path], r'class="btn head-cta" href="[./]*early-access/">')

    def test_cta_url_replaces_the_email(self):
        with settings(CTA_URL="https://forms.example.com/pilot"):
            page = build.render(cache=empty_cache(), domain=None)["early-access/index.html"]
        self.assertIn('href="https://forms.example.com/pilot"', page)
        self.assertNotIn("?subject=", page)

    def test_analytics_and_verification_when_set(self):
        with settings(ANALYTICS={"src": "https://plausible.io/js/script.tagged-events.js",
                                 "domain": "chairtab.app", "cta_event": "Pilot request"},
                      SEARCH_CONSOLE_VERIFICATION="abc123"):
            files = build.render(cache=empty_cache(), domain=None)
        script = ('<script defer data-domain="chairtab.app" '
                  'src="https://plausible.io/js/script.tagged-events.js"></script>')
        for path in ["index.html", "support/index.html", "how-it-works/index.html"]:
            self.assertIn(script, files[path])
        self.assertIn('plausible-event-name=Pilot+request', files["early-access/index.html"])
        # Search Console reads the tag from the home page only.
        self.assertIn('<meta name="google-site-verification" content="abc123">',
                      files["index.html"])
        self.assertNotIn("google-site-verification", files["support/index.html"])


class StructuredDataTest(unittest.TestCase):
    def setUp(self):
        self.files = build.render(cache=empty_cache(), domain=None)

    def test_home_describes_the_app_without_price_or_rating(self):
        data = json_lds(self.files["index.html"])
        graph = {n["@type"]: n for d in data for n in d.get("@graph", [])}
        app = graph["SoftwareApplication"]
        self.assertEqual(app["name"], C.APP_NAME)
        self.assertEqual(app["operatingSystem"], "iOS, Android")
        for claim in ["offers", "aggregateRating", "review", "downloadUrl"]:
            self.assertNotIn(claim, app)
        self.assertEqual(graph["Organization"]["name"], C.PUBLISHER)

    def test_faq_data_matches_the_questions_on_the_page(self):
        for path in ["index.html", "support/index.html", "tips-and-payday/index.html",
                     "nail-salons/index.html", "early-access/index.html"]:
            with self.subTest(path):
                page = self.files[path]
                faq = [d for d in json_lds(page) if d.get("@type") == "FAQPage"]
                self.assertEqual(len(faq), 1)
                for q in faq[0]["mainEntity"]:
                    self.assertIn(html.escape(q["name"], quote=False), page)
                    self.assertTrue(q["acceptedAnswer"]["text"])
                    self.assertNotIn("<", q["acceptedAnswer"]["text"])

    def test_structured_data_is_valid_json_everywhere(self):
        for path, text in self.files.items():
            if path.endswith(".html"):
                with self.subTest(path):
                    for d in json_lds(text):
                        self.assertEqual(d["@context"], "https://schema.org")


class LegalTest(unittest.TestCase):
    def test_placeholder_until_hub_publishes(self):
        page, mirrored = build.build_legal("privacy", empty_cache(), build.base_url(None))
        self.assertFalse(mirrored)
        self.assertIn('content="noindex"', page)
        self.assertNotIn('rel="canonical"', page)
        self.assertIn(C.LEGAL["privacy"]["source"], page)

    def test_mirror_points_search_engines_at_hub(self):
        cache = empty_cache()
        (cache / "terms.html").write_text("<article><h1>Terms</h1><p>Be kind.</p></article>")
        page, mirrored = build.build_legal("terms", cache, build.base_url(None))
        self.assertTrue(mirrored)
        self.assertIn("<p>Be kind.</p>", page)
        self.assertIn(f'<link rel="canonical" href="{C.LEGAL["terms"]["source"]}">', page)
        self.assertNotIn("noindex", page)
        self.assertIn("mirrored from it", page)
        # Mirrored copies belong to the hub, so they stay out of this site's sitemap.
        files = build.render(cache=cache, domain=None)
        self.assertNotIn("terms/", files["sitemap.xml"])

    def test_extract_article_is_inert_and_relinked(self):
        source = C.LEGAL["privacy"]["source"]
        body = build.extract_article(ARTICLE, source)
        self.assertTrue(body.startswith('<article class="legal-document current-document">'))
        self.assertNotIn("hub nav", body)
        self.assertNotIn("<script", body)
        self.assertNotIn("onclick", body)
        self.assertIn(f'href="{source}archive.html"', body)
        self.assertIn('href="https://legal.neuera.app/data/"', body)
        self.assertIn('href="../terms/#use"', body)
        self.assertIn('href="../privacy/"', body)
        self.assertIn('href="#s2"', body)
        self.assertIn('href="mailto:hello@neuera.app"', body)

    def test_extract_article_fails_loudly_without_article(self):
        with self.assertRaises(SystemExit):
            build.extract_article("<html><body>Not found</body></html>", "https://x/")


class DomainTest(unittest.TestCase):
    def test_custom_domain_writes_cname_and_canonicals(self):
        files = build.render(cache=empty_cache(), domain="www.chairtab.app")
        self.assertEqual(files["CNAME"], "www.chairtab.app\n")
        self.assertIn('<link rel="canonical" href="https://www.chairtab.app/">',
                      files["index.html"])
        self.assertIn("<loc>https://www.chairtab.app/support/</loc>", files["sitemap.xml"])

    def test_one_setting_moves_every_absolute_url(self):
        files = build.render(cache=empty_cache(), domain="chairtab.app")
        for path, text in files.items():
            with self.subTest(path):
                self.assertNotIn(C.PAGES_URL, text)
        home = files["index.html"]
        self.assertIn('<meta property="og:url" content="https://chairtab.app/">', home)
        self.assertIn('content="https://chairtab.app/assets/icons/share.png"', home)
        self.assertIn('"url":"https://chairtab.app/"', home)
        self.assertIn("Sitemap: https://chairtab.app/sitemap.xml", files["robots.txt"])
        self.assertIn('href="https://chairtab.app/support/"', files["404.html"])

    def test_write_and_check_round_trip(self):
        out = Path(tempfile.mkdtemp())
        files = build.render(cache=empty_cache(), domain="www.chairtab.app")
        self.assertEqual(len(build.stale(files, out)), len(files))
        build.write(files, out)
        self.assertEqual(build.stale(files, out), [])
        # Dropping the domain removes the CNAME rather than leaving it behind.
        plain = build.render(cache=empty_cache(), domain=None)
        self.assertIn("CNAME", build.stale(plain, out))
        build.write(plain, out)
        self.assertFalse((out / "CNAME").exists())
        self.assertEqual(build.stale(plain, out), [])


class CommittedOutputTest(unittest.TestCase):
    def test_committed_site_matches_content(self):
        self.assertEqual(build.stale(build.render()), [],
                         "run: python3 website/site/build.py")


if __name__ == "__main__":
    unittest.main()
