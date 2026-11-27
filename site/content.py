"""Every word on the Salon Ledger website. build.py owns layout; this file owns copy.

Copy is trusted HTML: fragments may carry inline tags such as <strong> or <a>.
Links between pages are written as {page:NAME} (home, support, privacy, terms) and
resolved by the builder, so the site works under any base path.
"""

# Set to "www.ledger.salon" once the domain is bought and DNS points at GitHub Pages.
# The builder then writes CNAME and uses the domain for canonical URLs and the sitemap.
CUSTOM_DOMAIN = None
PAGES_URL = "https://modirniya.github.io/ledger.salon/"

APP_NAME = "Salon Ledger"
PUBLISHER = "NeuEra Apps LLC"
CONTACT_EMAIL = "hello@neuera.app"
YEAR = 2026

LEGAL_HUB = "https://legal.neuera.app/salonledger/"

HOME = {
    "title": "Salon Ledger: the ticket pad for any salon",
    "desc": "Salon Ledger replaces the paper ticket pad in nail and hair salons, barbershops, "
            "lash and brow studios, spas, massage and makeup studios. Staff log tickets on their own phones, even "
            "offline; the owner gets per-person totals for payday.",
    "eyebrow": "For every kind of salon",
    "h1": "The ticket pad, on every phone in your salon.",
    "lede": "Salon Ledger replaces the paper service-ticket pad. Your techs, stylists, "
            "barbers or therapists each log tickets on their own phone in a few seconds, "
            "even with no Wi-Fi. You see every ticket and get each person's totals for "
            "payday in one tap.",
    "status": "Salon Ledger is in closed testing on iPhone and Android. "
              "Want to try it in your salon? Write to {email}.",
    "sections": [
        {
            "id": "why",
            "h2": "Paper tickets cost you on payday",
            "body": [
                "Paper stubs are slow to total, easy to lose and hard to read. Every pay "
                "period someone hand-adds a stack per person, and when a number is wrong "
                "there is no way to see who changed what.",
            ],
        },
        {
            "id": "salons",
            "h2": "Set up for your kind of salon",
            "body": [
                "Pick your type of salon: Nail, Hair, Barber, Lash &amp; Brow, Skin &amp; "
                "Spa, Massage, Makeup or Other. You start with a service menu for that "
                "type, grouped into categories, and you change it to match yours: names, "
                "prices, order.",
                "Choose what your staff are called: Techs, Stylists, Barbers, Artists, "
                "Estheticians, Therapists, Providers or just Staff. That word is used on every screen, "
                "in the report and in the CSV.",
            ],
        },
        {
            "id": "how",
            "h2": "How it works",
            "columns": [
                {
                    "h3": "For your staff",
                    "items": [
                        "Link your phone once by scanning a code from the owner. "
                        "No account, no password.",
                        "New ticket: tap the services, add a tip, save. The total adds "
                        "itself.",
                        "Long menu? Find a service by category, in your recent ones, or "
                        "by typing a few letters.",
                        "Services priced \u201cFrom $X\u201d (a balayage, a long-hair "
                        "cut) ask for the real price on the keypad.",
                        "See today's tickets and your running total. Fix or void your own "
                        "tickets until the owner closes the period.",
                    ],
                },
                {
                    "h3": "For the owner",
                    "items": [
                        "Add your staff and your service menu with your own prices.",
                        "See every ticket by person and day, and fix any of them.",
                        "Every change is kept: who changed a ticket, when, and what it "
                        "was before.",
                        "Close past days so they can't change after payday.",
                    ],
                },
            ],
        },
        {
            "id": "offline",
            "h2": "No Wi-Fi? Keep working.",
            "body": [
                "Tickets are saved on the phone first and sent in the background when a "
                "connection comes back. Nothing waits on the network, and a small counter "
                "shows anything not sent yet.",
                "Tickets that arrive late, or dated inside a closed period, go to the "
                "owner's review list instead of silently changing totals.",
            ],
        },
        {
            "id": "payday",
            "h2": "Payday in one tap",
            "body": [
                "Pick a date range and get each person's service total, cash and card "
                "tips, and ticket count. Export it as a CSV for your spreadsheet or "
                "accountant.",
            ],
        },
        {
            "id": "scope",
            "h2": "What it doesn't do",
            "body": [
                "Salon Ledger does one job: it replaces the ticket pad. It does not:",
            ],
            "list": [
                "take payments or process tips (tips are recorded, not charged);",
                "calculate commission or run payroll (you apply your own split to the totals);",
                "book appointments or keep client profiles. No customer information is "
                "entered at all;",
                "sell retail products, track inventory, or handle booth or chair rent.",
            ],
        },
    ],
}

SUPPORT = {
    "title": "Support: Salon Ledger",
    "desc": "Answers to common questions about Salon Ledger, and how to reach us.",
    "eyebrow": "Support",
    "h1": "Questions and answers",
    "lede": "Can't find your answer? Write to {email}.",
    "faq": [
        ("How does a staff member link their phone?",
         "In the owner app, open <strong>Team</strong>, pick the person and tap "
         "<strong>Link phone</strong>. On their phone, choose <strong>Link this "
         "phone</strong> and scan the code, or type it. The code works once and expires "
         "after 10 minutes."),
        ("What happens without Wi-Fi?",
         "Staff keep logging tickets as usual. They are stored on the phone and sent "
         "automatically once the phone is back online."),
        ("Someone got a new phone, or left the salon.",
         "Tap <strong>Link phone</strong> again for that person: the new code unlinks the "
         "old phone. For someone who left, tap <strong>Turn off</strong>. Their past "
         "tickets stay in your reports."),
        ("Can staff change a ticket after payday?",
         "Not once you close those days. In the <strong>Salon</strong> tab, tap "
         "<strong>Close days before…</strong> and your staff can no longer change tickets from "
         "those days. You still can, and every change is recorded in the ticket's history."),
        ("What does void do?",
         "A void takes a ticket out of the totals for good. The ticket itself is never "
         "deleted, so it still shows in the history."),
        ("How do I get totals for payroll?",
         "Open <strong>Report</strong>, choose the dates and tap <strong>Export CSV</strong>. Salon Ledger "
         "shows totals; your commission rules are applied by you."),
        ("How do I delete my salon's data?",
         "Email {email} from the owner's sign-in address and we'll delete the salon, its "
         "staff and its tickets. Uninstalling the app from a staff member's phone removes the "
         "tickets stored on that phone."),
    ],
}

LEGAL = {
    "privacy": {
        "label": "Privacy Policy",
        "title": "Privacy Policy: Salon Ledger",
        "desc": "How Salon Ledger handles the information in your salon's tickets.",
        "source": LEGAL_HUB + "privacy/",
    },
    "terms": {
        "label": "Terms of Use",
        "title": "Terms of Use: Salon Ledger",
        "desc": "The terms for using Salon Ledger.",
        "source": LEGAL_HUB + "terms/",
    },
}

LEGAL_PENDING = (
    "Salon Ledger's {label} is being finalized. It will be published at "
    '<a href="{source}">{source_short}</a>, its permanent home, and mirrored on this page. '
    "Questions in the meantime: {email}."
)

LEGAL_MIRROR_NOTE = (
    "This document is published at <a href=\"{source}\">{source_short}</a>, which is its "
    "source of truth and where every past version stays readable. The copy above is "
    "mirrored from it."
)

NOT_FOUND = {
    "title": "Page not found: Salon Ledger",
    "desc": "This page doesn't exist.",
    "h1": "Page not found",
    "lede": "The page you asked for isn't here. Try the {page:home} or {page:support}.",
}
