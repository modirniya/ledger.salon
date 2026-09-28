# ledger.salon

The public website for [Salon Ledger](https://modirniya.github.io/ledger.salon/): what the app is, support, and mirrors of its Privacy Policy and Terms of Use.

This repository is published from the `website/` directory of the (private) app repository by `tool/publish_website.sh`. Edit it there, not here.

- `site/content.py` holds every word; `site/build.py` renders the pages (Python 3.10+, stdlib only).
- `python3 site/build.py` rebuilds; `--check` fails when the committed output is stale.
- `python3 site/build.py --sync-legal` re-fetches the policies from [legal.neuera.app/salonledger](https://legal.neuera.app/salonledger/), their source of truth, into `site/legal_cache/`. Until the policies are published there, the privacy and terms pages say so.
- Tests: `python3 -m unittest discover -s site`.
- Custom domain: set `CUSTOM_DOMAIN` in `site/content.py` and rebuild. That writes `CNAME` and moves canonical URLs and the sitemap to the domain.
