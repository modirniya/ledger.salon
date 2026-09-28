"""Tests for the website generator. Run: python3 -m unittest discover -s website/site"""

import posixpath
import re
import tempfile
import unittest
from pathlib import Path

import build
import content as C

HREF_RE = re.compile(r'\b(?:href|src)="([^"]*)"')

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
        for path in ["index.html", "support/index.html", "privacy/index.html",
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
                target = resolve(page, href, self.base)
                if target is None:
                    continue
                with self.subTest(page=page, href=href):
                    self.assertIn(target, self.files)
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
        self.assertEqual(locs, [self.base, self.base + "support/"])
        self.assertIn(f"Sitemap: {self.base}sitemap.xml", self.files["robots.txt"])

    def test_contact_email_is_linked(self):
        self.assertIn(f'href="mailto:{C.CONTACT_EMAIL}"', self.files["support/index.html"])


class LegalTest(unittest.TestCase):
    def test_placeholder_until_hub_publishes(self):
        page, mirrored = build.build_legal("privacy", empty_cache())
        self.assertFalse(mirrored)
        self.assertIn('content="noindex"', page)
        self.assertNotIn('rel="canonical"', page)
        self.assertIn(C.LEGAL["privacy"]["source"], page)

    def test_mirror_points_search_engines_at_hub(self):
        cache = empty_cache()
        (cache / "terms.html").write_text("<article><h1>Terms</h1><p>Be kind.</p></article>")
        page, mirrored = build.build_legal("terms", cache)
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
        files = build.render(cache=empty_cache(), domain="www.ledger.salon")
        self.assertEqual(files["CNAME"], "www.ledger.salon\n")
        self.assertIn('<link rel="canonical" href="https://www.ledger.salon/">',
                      files["index.html"])
        self.assertIn("<loc>https://www.ledger.salon/support/</loc>", files["sitemap.xml"])

    def test_write_and_check_round_trip(self):
        out = Path(tempfile.mkdtemp())
        files = build.render(cache=empty_cache(), domain="www.ledger.salon")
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
