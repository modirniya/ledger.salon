# Chairtab website

The public website for [Chairtab](https://chairtab.app/), served by GitHub Pages from [modirniya/ledger.salon](https://github.com/modirniya/ledger.salon): what the app is, support, and mirrors of its Privacy Policy and Terms of Use.

This repository is published from the `website/` directory of the (private) app repository by `tool/publish_website.sh`. Edit it there, not here.

- `site/content.py` holds every word; `site/build.py` renders the pages (Python 3.10+, stdlib only).
- `python3 site/build.py` rebuilds; `--check` fails when the committed output is stale.
- `python3 site/build.py --sync-legal` re-fetches the policies from [legal.neuera.app/salonledger](https://legal.neuera.app/salonledger/), their source of truth, into `site/legal_cache/`. Until the policies are published there, the privacy and terms pages say so.
- Tests: `python3 -m unittest discover -s site`.
- Custom domain: set `CUSTOM_DOMAIN` in `site/content.py` and rebuild. That writes `CNAME` and moves canonical URLs, social-share tags, structured data and the sitemap to the domain.
- Market-test settings, all off by default: `CTA_URL` (a hosted form instead of the pilot email), `ANALYTICS` (a Plausible-style script), `SEARCH_CONSOLE_VERIFICATION`.
- `assets/`: self-hosted fonts (Fraunces and Inter, SIL Open Font License, licences alongside), the app's screens (`site/screens.py`) and icons. Pages load nothing from other hosts unless analytics is turned on.
