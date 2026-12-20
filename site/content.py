"""Every word on the Chairtab website. build.py owns layout; this file owns copy.

Copy is trusted HTML: fragments may carry inline tags such as <strong> or <a>.
Links between pages are written as {page:NAME} (home, about, support, privacy, terms, delete,
early, how, payday, nail, hair, barber) and resolved by the builder, so the site works under
any base path. {email} is the contact address as a link.
"""

# ---------------------------------------------------------------------------
# Settings. Every outside service is off by default; see docs/deploy.md §6.
# ---------------------------------------------------------------------------

# The one switch for the domain: "chairtab.app" (bought 2026-12-17; DNS points at GitHub
# Pages and Pages issued its HTTPS certificate on 2026-12-18; see docs/deploy.md §6). The
# builder writes CNAME and moves canonical links, og:url, og:image, structured data, the
# sitemap and robots.txt to the domain. None goes back to PAGES_URL.
CUSTOM_DOMAIN = "chairtab.app"
PAGES_URL = "https://modirniya.github.io/ledger.salon/"

# The call to action's target. None sends people to an email to CONTACT_EMAIL with the
# subject and body below. Set it to a hosted form's https:// address to use that instead
# (the privacy policy must then name the form provider).
CTA_URL = None
CTA_SUBJECT = "Chairtab pilot"
CTA_BODY = ("Salon name and city:\n"
            "Type of salon:\n"
            "How many staff:\n"
            "What you use for tickets today:\n")

# Analytics, off by default (no third-party request at all). To turn it on, give the
# script's address and the domain it counts, Plausible-style, for example:
#   ANALYTICS = {"src": "https://plausible.io/js/script.tagged-events.js",
#                "domain": "chairtab.app", "cta_event": "Pilot request"}
# "cta_event" (optional) tags the pilot request link as a custom event.
# The privacy policy must name the analytics provider before this is switched on.
ANALYTICS = None

# Google Search Console's HTML-tag verification code (the content="..." value only).
# Empty: no tag. Emitted on the home page only.
SEARCH_CONSOLE_VERIFICATION = ""

# The date in the sitemap's <lastmod>. Change it when the pages change.
SITE_UPDATED = "2026-12-19"

APP_NAME = "Chairtab"
PUBLISHER = "NeuEra Apps LLC"
CONTACT_EMAIL = "hello@neuera.app"
YEAR = 2026

LEGAL_HUB = "https://legal.neuera.app/salonledger/"

# ---------------------------------------------------------------------------
# Copy. Every sentence must be true of the app as it is today: no price, no store,
# no customers, no ratings. <strong> is kept for the app's own button and tab labels
# (a test checks each against lib/l10n/app_en.arb); use <em> for emphasis.
# ---------------------------------------------------------------------------

SHARE_ALT = "Chairtab: the ticket pad, on every phone in your salon."
FOOTER_TAGLINE = "The ticket pad for any salon. Made by {publisher}."
# The header's links, and the footer's columns, by page name. Feature pages use their
# "nav" label; the others use FOOTER_LABELS.
NAV = ["how", "payday", "support"]
FOOTER = [
    ("Product", ["how", "payday", "early", "about"]),
    ("Salons", ["nail", "hair", "barber"]),
    ("Help", ["support", "delete", "privacy", "terms"]),
]
FOOTER_LABELS = {"about": "About", "support": "Support", "delete": "Delete your account", "privacy": "Privacy",
                 "terms": "Terms"}
FAQ_H2 = "Questions"
EARLY_BAND = {"h2": "Ready when you are.",
              "body": "One email with a few lines about your salon is all it takes."}
MENU_NOTE = "Starting prices. You set your own."

STATUS = ("Chairtab is in a small pilot on iPhone and Android. "
          "It isn't in the app stores yet.")

CTA = {
    "label": "Join the pilot",
    "send": "Email us to join",
    "send_form": "Ask to join",
}

# Shown as alt text and as the caption under the app's screens.
SCREENS = {
    "new-ticket": "The New Ticket screen: Women's Cut $65 and Deep Condition $25 picked "
                  "from the Treatments category, a $15 card tip, and Save · $105.00.",
    "payday-report": "The Payday report for one week: each stylist's services, cash "
                     "tips, card tips and ticket count, with a total row.",
    "staff-day": "A stylist's Today screen: six numbered tickets with their services "
                 "and amounts, and the day's total of $610.00.",
    "owner-tickets": "The owner's Tickets tab: today's tickets from every stylist, each "
                     "with its number, time and services.",
    "team": "The owner's Team tab: five stylists, four with a phone linked.",
    "setup": "Setting up a salon: name, type of salon (Hair is picked), what the staff "
             "are called (Stylists) and the time zone.",
}
SCREEN_NOTE = "Real app screens, with example data."

HOME = {
    "title": "Chairtab: the ticket pad for any salon",
    "desc": "Staff log service tickets and tips on their own phones, even offline. The "
            "owner sees every ticket and gets each person's totals for payday. Now in pilot.",
    "eyebrow": "For every kind of salon",
    "h1": "The ticket pad, on every phone in your salon.",
    "h1_html": "The ticket pad, on <em>every phone</em> in your salon.",
    "lede": "Chairtab replaces the paper service-ticket pad. Each tech, stylist or "
            "barber logs tickets on their own phone in a few taps, even with no Wi-Fi. "
            "You see every ticket, and each person's totals for payday, with cash and "
            "card tips apart.",
    "secondary": "See how it works",
    "hero_screens": ["payday-report", "new-ticket"],
    "hero_labels": ["Owner", "Staff phone"],
    "pain": {
        "id": "why",
        "eyebrow": "The problem",
        "h2": "Paper tickets cost you on payday.",
        "body": [
            "Stubs are slow to add up, easy to lose and hard to read. Every pay period "
            "someone totals a stack per person by hand, and when a number is wrong there "
            "is no way to see who changed what.",
        ],
        "stub": {
            "alt": "A paper ticket stub: a smudged service, a crossed-out total and a tip "
                   "with a question mark.",
            "head": ["No. 0412", "Tech: Jen?"],
            "rows": [("Gel mani", "35"), ("Design (2 nails)", "10"),
                     ("Tip", '<span class="q">cash?</span>'),
                     ("Total", "<s>40</s> 45")],
        },
    },
    "steps": {
        "id": "steps",
        "eyebrow": "How it works",
        "h2": "From ticket to payday, in three steps.",
        "items": [
            ("Link each phone once",
             "You show a code; your staff member scans it. No account and no password "
             "for staff."),
            ("Log a ticket in a few taps",
             "Tap the services, add the tip as cash or card, save. The total adds "
             "itself, and each ticket gets its own number, like OP2-0927-04."),
            ("Pull payday totals",
             "Pick the dates and see each person's services, cash tips, card tips and "
             "ticket count. Export a CSV for your spreadsheet."),
        ],
    },
    "features": {
        "id": "features",
        "eyebrow": "Why salons pick it",
        "h2": "It does one job, and does it well.",
        "items": [
            ("phone", "Every phone, not one front-desk tablet",
             "Each staff member logs their own tickets on the phone in their pocket."),
            ("offline", "No Wi-Fi? Keep working",
             "Tickets are saved on the phone first and sent when it's back online. A "
             "counter shows anything not sent yet."),
            ("tip", "Cash and card tips, kept apart",
             "The tip goes on the ticket when it happens, so cash tips aren't left to "
             "memory on payday."),
            ("history", "Every change on the record",
             "Fix any ticket and the history shows who changed it, when, and what it was "
             "before. A void is final and stays visible."),
            ("lock", "Close days after payday",
             "Once you close past days, staff can't change those tickets. A ticket "
             "dated on a closed day waits in a review list instead of moving your "
             "totals; one that arrives late is counted and flagged for you to check."),
            ("register", "Keep how you book and get paid",
             "Chairtab takes no payments and books nothing, so your booking app and "
             "card machine stay as they are."),
        ],
    },
    "salons": {
        "id": "salons",
        "eyebrow": "Any kind of salon",
        "h2": "Set up for your salon, in your words.",
        "body": [
            "Pick your type of salon and start with a service menu for it, grouped into "
            "categories. Then make it yours: names, prices and order. Pick what your "
            "staff are called, and that word is used on every screen, in the report and "
            "in the CSV.",
        ],
        # (type, what staff are called by default, page or None)
        "types": [
            ("Nail", "Techs", "nail"),
            ("Hair", "Stylists", "hair"),
            ("Barber", "Barbers", "barber"),
            ("Lash &amp; Brow", "Artists", None),
            ("Skin &amp; Spa", "Estheticians", None),
            ("Massage", "Therapists", None),
            ("Makeup", "Artists", None),
            ("Other", "Staff", None),
        ],
        "screen": "setup",
    },
    "scope": {
        "id": "scope",
        "eyebrow": "Plain about it",
        "h2": "What it doesn't do.",
        "body": ["Chairtab replaces the ticket pad. It does not:"],
        "list": [
            "take payments or process tips: tips are recorded, not charged;",
            "calculate commission or run payroll: you apply your own split to the totals;",
            "book appointments or keep client profiles: no customer information is "
            "entered at all;",
            "sell retail products, track inventory, or handle booth or chair rent.",
        ],
    },
    "faq": [
        ("Is it ready to use?",
         "Chairtab is in a small pilot on iPhone and Android. It isn't in the app "
         "stores yet. The {page:early} tells you how to join."),
        ("What does it cost?",
         "There is no price yet. Ask us about the pilot."),
        ("Do my staff need their own login?",
         "No. The owner signs in with an email and password; a staff member's phone is "
         "linked with a one-time code from the owner."),
        ("What do I need?",
         "An iPhone or Android phone for you and for each staff member who logs tickets. "
         "The owner's screens need an internet connection; staff phones work offline."),
    ],
    "faq_eyebrow": "Questions",
    "faq_h2": "Before you ask.",
    "band": {
        "h2": "Be one of the first salons on it.",
        "body": "We're looking for a few salons to use Chairtab in place of their "
                "ticket pad and tell us what works.",
    },
}

# Pages beyond the home page, in sitemap order. "nav" labels them in the header and
# footer; "link" names them inside a sentence ({page:NAME}). Each has a hero (with a
# screen), sections, optional questions, and the call to action at the end.
FEATURE_PAGES = {
    "how": {
        "path": "how-it-works/",
        "link": "how it works page",
        "nav": "How it works",
        "title": "How Chairtab works: tickets, tips, payday",
        "desc": "Link each phone with a code, log a ticket in a few taps, fix and close "
                "days, export a CSV for payday. The whole flow, step by step.",
        "eyebrow": "How it works",
        "h1": "Paper pad in, payday totals out.",
        "lede": "One app for iPhone and Android with two roles: the owner, who sees "
                "everything, and staff, who log their own tickets. Here is a day, start "
                "to finish.",
        "screen": "staff-day",
        "sections": [
            {"id": "setup", "h2": "Set up the salon",
             "steps": [
                 "Install the app, tap <strong>I'm the owner</strong> and sign in with "
                 "your email and a password.",
                 "Name the salon, pick its type and time zone, and choose what your staff "
                 "are called.",
                 "Check the starter menu under <strong>Salon</strong> → <strong>Service "
                 "menu</strong>: rename services, change prices, hide what you don't do, "
                 "and drag the common ones to the top.",
             ],
             "screen": "setup"},
            {"id": "link", "h2": "Link each staff member's phone",
             "body": [
                 "In <strong>Team</strong>, add the person and tap <strong>Link "
                 "phone</strong>. On their phone they tap <strong>Link this "
                 "phone</strong> and scan the code, or type it. The code works once and "
                 "expires after 10 minutes.",
                 "A new phone? Tap <strong>Link a new phone</strong>: the old phone keeps "
                 "working until the new one uses the code, then sends what it saved. "
                 "Someone left? Tap <strong>Turn off</strong>: what their phone saved "
                 "before still reaches your reports, and <strong>Turn on</strong> brings "
                 "the same phone back.",
             ],
             "screen": "team"},
            {"id": "ticket", "h2": "Log a ticket",
             "body": [
                 "Tap <strong>New Ticket</strong>, tap the services, add a tip and pick "
                 "<strong>Cash</strong> or <strong>Card</strong>, then "
                 "<strong>Save</strong>. The total adds itself; it is never typed in.",
                 "A long menu? Find a service by category, in <strong>Recent</strong>, "
                 "or by typing a few letters. A service marked <strong>Price "
                 "varies</strong> asks for the real price on the keypad.",
                 "Staff see today's tickets and their running total, and can fix or void "
                 "their own tickets until the owner closes those days.",
             ],
             "screen": "new-ticket"},
            {"id": "offline", "h2": "When there's no Wi-Fi",
             "body": [
                 "A ticket is saved on the phone before the screen says it's done, and "
                 "sent in the background when a connection comes back. Nothing waits on "
                 "the network. A counter shows anything not sent yet, and after 12 hours "
                 "the phone asks to be connected.",
             ]},
            {"id": "owner", "h2": "See and fix every ticket",
             "body": [
                 "In <strong>Tickets</strong> the owner sees every ticket by person and "
                 "day, and can fix or void any of them. Each ticket's "
                 "<strong>History</strong> shows who changed it, when, and what it was "
                 "before.",
                 "If you also do services, add yourself to the team and log your own "
                 "tickets from the owner's screens.",
             ],
             "screen": "owner-tickets"},
            {"id": "payday", "h2": "Close the days and pay",
             "steps": [
                 "<strong>Salon</strong> → <strong>Close days before…</strong>: pick the "
                 "first day of the new pay period. Staff can no longer change the closed "
                 "days; you still can, and it's recorded.",
                 "<strong>Review</strong>: tickets sent more than 48 hours late are "
                 "counted and flagged; tickets dated on a closed day are held out of "
                 "totals until you <strong>Accept</strong> them. Accept all from one "
                 "person takes one tap.",
                 "<strong>Report</strong>: pick the dates and tap <strong>Export "
                 "CSV</strong>.",
             ],
             "screen": "payday-report"},
        ],
        "faq": [],
    },
    "payday": {
        "path": "tips-and-payday/",
        "link": "tips and payday page",
        "nav": "Tips & payday",
        "title": "Tip and payday totals for salon staff",
        "desc": "Each person's service total, cash tips and card tips for any dates, in "
                "one screen and a CSV. You apply your own commission split.",
        "eyebrow": "Tips and payday",
        "h1": "Each person's totals, cash and card tips apart.",
        "lede": "Pick any dates and Chairtab adds up every ticket for each staff "
                "member: services, cash tips, card tips and how many tickets. No stack "
                "of stubs, no adding machine.",
        "screen": "payday-report",
        "sections": [
            {"id": "report", "h2": "What the report shows",
             "body": ["For each staff member, in your salon's word for them:"],
             "list": [
                 "the service total;",
                 "cash tips and card tips, apart and together;",
                 "the number of tickets;",
                 "a total row for the whole salon.",
             ],
             "after": [
                 "Presets cover this week, last week and this month, or pick any range. "
                 "<strong>Export CSV</strong> gives the same table as a file with the "
                 "columns Services, Cash tips, Card tips, Tips total and Tickets, ready "
                 "for a spreadsheet or your accountant.",
             ]},
            {"id": "tips", "h2": "Tips recorded when they happen",
             "body": [
                 "The tip is part of the ticket: the staff member keys the amount and "
                 "taps <strong>Cash</strong> or <strong>Card</strong> before saving. "
                 "Chairtab records tips; it doesn't charge or pay them out.",
             ]},
            {"id": "trust", "h2": "Totals you can trust",
             "list": [
                 "Totals are always added up from the ticket lines and tip, never typed.",
                 "A void takes a ticket out of the totals for good; the ticket stays in "
                 "the history.",
                 "Tickets that arrive more than 48 hours late are counted and flagged in "
                 "<strong>Review</strong>. Tickets dated on a day you closed wait there "
                 "and stay out of the totals until you accept them. The report and the "
                 "CSV show both, per person.",
                 "Every change records who made it and what the ticket was before.",
             ]},
            {"id": "commission", "h2": "Commission stays your call",
             "body": [
                 "Salons split pay in many ways: 50/50, a sliding scale, product costs "
                 "taken off first. Chairtab doesn't calculate commission or run "
                 "payroll. It gives you the totals each split starts from, so you, or "
                 "your spreadsheet, apply your own rule.",
             ]},
        ],
        "faq": [
            ("Does Chairtab calculate commission?",
             "No. It gives each person's service and tip totals for the dates you pick; "
             "you apply your own split."),
            ("Can I see cash tips and card tips separately?",
             "Yes. The report and the CSV have a column for each, and one for both "
             "together."),
            ("What if a staff member fixes a ticket after payday?",
             "Close those days first. After that, staff can't change them, and any "
             "change you make is recorded in the ticket's history."),
        ],
    },
    "nail": {
        "path": "nail-salons/",
        "link": "nail salons page",
        "nav": "Nail salons",
        "title": "Chairtab for nail salons: tickets and tips",
        "desc": "Replace the nail salon ticket pad. Techs log full sets, fills and nail "
                "art on their own phones; you get each tech's totals and tips for payday.",
        "eyebrow": "For nail salons",
        "h1": "The nail salon ticket pad, on every tech's phone.",
        "lede": "Techs tap the services, key the price when it varies, add the tip and "
                "save. You see every ticket, and each tech's totals for payday.",
        "screen": "new-ticket",
        "sections": [
            {"id": "menu", "h2": "A starter menu that looks like your pad",
             "body": [
                 "Pick <em>Nail</em> when you set up and you start with the services "
                 "from a paper nail-salon ticket pad, in categories. Change any name or "
                 "price, hide what you don't do, add your own.",
             ],
             "menu": "nail"},
            {"id": "prices", "h2": "Prices that change ticket to ticket",
             "body": [
                 "Full sets, fills and nail art rarely cost the same twice. Mark a "
                 "service <strong>Price varies</strong> and it asks the tech for the real "
                 "price on the keypad each time; the ticket can't be saved without it.",
             ]},
            {"id": "techs", "h2": "Each tech, their own tickets",
             "body": [
                 "Every tech logs on their own phone and sees their day's tickets and "
                 "total. Each ticket gets a number per tech per day, like OP3-0926-04, "
                 "so a ticket is easy to find when someone asks.",
                 "The app is in English for now. It doesn't track turns or the walk-in "
                 "queue.",
             ]},
        ],
        "faq": [
            ("Do techs need an account?",
             "No. You link each tech's phone with a one-time code; there is no password "
             "to remember."),
            ("Does it handle cash tips?",
             "Yes. The tech picks Cash or Card for the tip on each ticket, and the "
             "report keeps them apart."),
        ],
    },
    "hair": {
        "path": "hair-salons/",
        "link": "hair salons page",
        "nav": "Hair salons",
        "title": "Chairtab for hair salons: stylist tickets and tips",
        "desc": "Stylists log cuts, colour and services priced \u201cfrom\u201d on their own "
                "phones; you get each stylist's totals and tips for payday.",
        "eyebrow": "For hair salons",
        "h1": "Cuts, colour and tips, logged by each stylist.",
        "lede": "A colour menu runs long and prices depend on the hair. Chairtab keeps "
                "up: stylists find any service fast and key the real price when it varies.",
        "screen": "new-ticket",
        "sections": [
            {"id": "menu", "h2": "A hair menu to start from",
             "body": [
                 "Pick <em>Hair</em> when you set up and you start with cuts, colour, "
                 "styling, treatments and texture services, each with a starting price. "
                 "Make it yours: names, prices, order.",
             ],
             "menu": "hair"},
            {"id": "find", "h2": "Fast with a long menu",
             "body": [
                 "Stylists find a service by category, in <strong>Recent</strong> (what "
                 "this phone uses most), or by typing a few letters.",
             ]},
            {"id": "from", "h2": "\u201cFrom\u201d prices, done right",
             "body": [
                 "A balayage or a long-hair cut marked <strong>Price varies</strong> asks "
                 "for the real price on the keypad. The ticket's total adds itself.",
             ]},
        ],
        "faq": [
            ("Can I call my staff stylists?",
             "Yes. Stylist is the default for a hair salon, and you can change it. The "
             "word is used on every screen, in the report and in the CSV."),
            ("Does it work for booth renters?",
             "It doesn't handle booth or chair rent. It records the tickets your staff "
             "log."),
        ],
    },
    "barber": {
        "path": "barbershops/",
        "link": "barbershops page",
        "nav": "Barbershops",
        "title": "Chairtab for barbershops: tickets and tips",
        "desc": "Barbers log cuts, fades and beard work in a few taps, cash tips "
                "included. The owner sees every barber's totals for payday.",
        "eyebrow": "For barbershops",
        "h1": "Every chair's tickets and tips, without the stubs.",
        "lede": "Barbers log each cut on their own phone, tip and all, and get back to the "
                "chair. You see each barber's day and their payday totals.",
        "screen": "staff-day",
        "sections": [
            {"id": "menu", "h2": "A barbershop menu to start from",
             "body": [
                 "Pick <em>Barber</em> when you set up and you start with haircuts, beard "
                 "and shave work, and extras. Rename, reprice or hide anything.",
             ],
             "menu": "barber"},
            {"id": "cash", "h2": "Cash tips on the record",
             "body": [
                 "Each ticket says whether the tip was cash or card, so cash tips are "
                 "counted the day they happen, not remembered on payday.",
             ]},
            {"id": "day", "h2": "Each barber's day at a glance",
             "body": [
                 "A barber sees today's tickets and running total on their phone. The "
                 "owner sees every barber's tickets, and can fix or void any of them, with "
                 "the change recorded.",
             ]},
        ],
        "faq": [
            ("Does it take payments?",
             "No. Chairtab records what was done and the tip; your card machine and "
             "cash drawer stay as they are."),
            ("Does it handle chair rent?",
             "No. It records tickets and gives totals per barber."),
        ],
    },
    "early": {
        "path": "early-access/",
        "link": "pilot page",
        "nav": "Join the pilot",
        "title": "Join the Chairtab pilot",
        "desc": "Chairtab is in a small pilot on iPhone and Android. Tell us about "
                "your salon to be one of the first to use it.",
        "eyebrow": "Early access",
        "h1": "Join the pilot.",
        "lede": "Chairtab is in a small pilot on iPhone and Android. It isn't in the "
                "app stores yet. We're looking for a few salons to use it in place of "
                "their ticket pad, and to tell us what works.",
        "screen": "payday-report",
        "cta_here": True,
        "sections": [
            {"id": "send", "h2": "Tell us about your salon",
             "body": ["Send us a few lines:"],
             "list": [
                 "your salon's name and city;",
                 "the type of salon;",
                 "how many staff log services;",
                 "what you use for tickets today.",
             ],
             "after": ["We reply by email."]},
            {"id": "need", "h2": "What you need",
             "list": [
                 "An iPhone or Android phone for you, and one for each staff member who "
                 "logs tickets.",
                 "About ten minutes to set up the salon and your menu, and a minute per "
                 "phone to link it.",
                 "An internet connection for the owner's screens. Staff phones work "
                 "offline.",
             ]},
            {"id": "next", "h2": "What happens next",
             "steps": [
                 "We send you a test invitation for iPhone or Android.",
                 "You set up the salon and link your staff's phones.",
                 "Your staff log tickets on their phones. If you like, keep the pad going "
                 "alongside for the first week and compare.",
                 "We ask what worked and what didn't.",
             ]},
        ],
        "faq": [
            ("What does it cost?",
             "There is no price yet. Ask us, and we'll tell you where things stand."),
            ("What happens to our data?",
             "Tickets hold services, prices and tips, never customer names. The "
             "{page:privacy} explains the rest, and the owner can delete the salon and "
             "all its data from inside the app."),
        ],
    },
}

# A few services from each type's starter menu (packages/shared/lib/src/starter_menus.dart),
# as (name, category, price in cents, price varies). test_build checks them against it.
MENUS = {
    "nail": [
        ("Mani & Pedi", "Mani & Pedi", 5500, False),
        ("French Manicure", "Mani & Pedi", 3000, False),
        ("Paraffin", "Mani & Pedi", 1000, False),
        ("Full Set", "Enhancements", 4500, True),
        ("Refills", "Enhancements", 3500, True),
        ("Gel/Refill", "Enhancements", 4500, True),
        ("Design Tip", "Enhancements", 5000, True),
        ("Nail Art", "Art", 500, True),
        ("Eyelash", "Wax & Lash", 2500, True),
    ],
    "hair": [
        ("Women's Cut", "Cuts", 5500, True),
        ("Men's Cut", "Cuts", 3500, False),
        ("Root Touch-Up", "Color", 7500, True),
        ("Balayage", "Color", 18000, True),
        ("Gloss/Toner", "Color", 4500, True),
        ("Blowout", "Styling", 4500, True),
        ("Deep Condition", "Treatments", 2500, False),
        ("Keratin Smoothing", "Texture", 25000, True),
    ],
    "barber": [
        ("Haircut", "Haircuts", 3500, False),
        ("Skin Fade", "Haircuts", 4000, False),
        ("Line Up", "Haircuts", 1500, False),
        ("Haircut & Beard", "Haircuts", 5500, False),
        ("Beard Trim", "Beard & Shave", 2500, False),
        ("Hot Towel Shave", "Beard & Shave", 4500, False),
        ("Design", "Extras", 1000, True),
        ("Gray Blend", "Extras", 3000, True),
    ],
}

SUPPORT = {
    "title": "Support: Chairtab",
    "desc": "Answers to common questions about Chairtab, and how to reach us.",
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
         "Tap <strong>Link a new phone</strong> for that person. The old phone keeps "
         "working until the new phone uses the code; then it is unlinked, and for 7 days "
         "it still sends the tickets it saved before. For someone who left, tap "
         "<strong>Turn off</strong>: tickets their phone saved before then still reach "
         "your reports, and <strong>Turn on</strong> brings the same phone back."),
        ("Can staff change a ticket after payday?",
         "Not once you close those days. In the <strong>Salon</strong> tab, tap "
         "<strong>Close days before…</strong> and your staff can no longer change tickets from "
         "those days. You still can, and every change is recorded in the ticket's history."),
        ("What does void do?",
         "A void takes a ticket out of the totals for good. The ticket itself is never "
         "deleted, so it still shows in the history."),
        ("How do I get totals for payroll?",
         "Open <strong>Report</strong>, choose the dates and tap <strong>Export CSV</strong>. Chairtab "
         "shows totals; your commission rules are applied by you."),
        ("How do I delete my salon's data?",
         "In the <strong>Salon</strong> tab, tap <strong>Delete salon and account</strong> "
         "and enter your password. That deletes the salon, its team, its tickets and your "
         "account for good, so export a report first if you need the totals. If you can't "
         "sign in, email {email} from the owner's sign-in address and we'll delete it for "
         "you. The {page:delete} has the details."),
    ],
}

DELETE = {
    "title": "Delete your account: Chairtab",
    "desc": "How to delete your Chairtab account and your salon's data, and what is "
            "kept.",
    "eyebrow": "Your data",
    "h1": "Delete your account",
    "lede": "The salon owner can delete their account, and with it the salon and "
            "everything in it, from inside the Chairtab app. It takes a minute and "
            "can't be undone.",
    "sections": [
        {"id": "in-the-app", "h2": "In the app",
         "steps": [
             "Sign in as the owner and open the <strong>Salon</strong> tab.",
             "Optional: open <strong>Report</strong> and tap <strong>Export CSV</strong> "
             "if you need the totals later. Nothing can be recovered afterwards.",
             "Back in <strong>Salon</strong>, scroll to the end and tap "
             "<strong>Delete salon and account</strong>.",
             "Enter your password and tap <strong>Delete for good</strong>.",
         ],
         "body": [
             "If you signed up but never set up a salon, tap <strong>More</strong> at the "
             "top of the setup screen, then <strong>Delete account</strong>.",
             "Forgot your password? Tap <strong>Forgot password?</strong> on the sign-in "
             "screen first.",
         ]},
        {"id": "by-email", "h2": "Without the app",
         "body": [
             "Write to {email} from the email address you sign in with, and ask us to "
             "delete your Chairtab account. We reply to confirm, and delete it within "
             "30 days.",
         ]},
        {"id": "what-is-deleted", "h2": "What is deleted",
         "list": [
             "Your sign-in account (email address and password).",
             "The salon: its name, time zone, type, settings and service menu.",
             "Every ticket and its full change history, including voided tickets.",
             "Your team: staff names and their codes.",
             "Every linked phone's access and its sign-in account. Those phones show "
             "<strong>This phone was unlinked</strong> and can no longer send or receive "
             "tickets.",
         ]},
        {"id": "what-is-kept", "h2": "What is kept",
         "list": [
             "A record that a salon was deleted and when: an internal ID and a date, with "
             "no names, emails or tickets.",
             "Database backups, which still hold the deleted data until they are replaced. "
             "They are kept for at most 5 days.",
             "Tickets already on a staff member's phone stay on that phone until the app "
             "is uninstalled from it.",
         ]},
        {"id": "staff", "h2": "For staff",
         "body": [
             "Staff have no account of their own: a phone is linked by the owner. To remove "
             "your tickets from a phone, uninstall the app. To have your name and tickets "
             "removed from the salon's records, ask the salon's owner, or write to {email}.",
         ]},
    ],
}

ABOUT = {
    "title": "About Chairtab",
    "desc": "What Chairtab is, who it's for, where it stands and who makes it.",
    "eyebrow": "About",
    "h1": "About Chairtab",
    "lede": "Chairtab is the ticket pad for any salon, on every phone in it.",
    "sections": [
        {"id": "what", "h2": "What it is",
         "body": [
             "Chairtab replaces the paper service-ticket pad. Each tech, stylist or "
             "barber logs tickets on their own phone in a few taps, even with no Wi-Fi. "
             "The owner sees every ticket, and each person's totals for payday, with cash "
             "and card tips apart.",
             "Every change is on the record: a ticket's history shows who changed it, "
             "when, and what it was before.",
         ]},
        {"id": "who-for", "h2": "Who it's for",
         "body": [
             "Salon owners and their staff: nail salons, hair salons, barbershops, lash "
             "and brow, skin and spa, massage, makeup and more. Pick your type of salon "
             "and Chairtab uses your words for your staff and starts you with a menu for "
             "it.",
             "It does one job. It takes no payments, books nothing, runs no payroll and "
             "holds no customer information, so your booking app and card machine stay "
             "as they are.",
         ]},
        {"id": "status", "h2": "Where it stands",
         "body": [
             "Chairtab is in a small pilot on iPhone and Android. It isn't in the app "
             "stores yet, and there is no price yet. The {page:early} tells you how to "
             "join.",
         ]},
        {"id": "who-makes-it", "h2": "Who makes it",
         "body": [
             "Chairtab is made by NeuEra Apps LLC, a small company in the United States. "
             "Its privacy policy and terms are published at "
             '<a href="https://legal.neuera.app/">legal.neuera.app</a>.',
             "Questions? Write to {email}, or see the {page:support}.",
         ]},
    ],
}

LEGAL = {
    "privacy": {
        "label": "Privacy Policy",
        "title": "Privacy Policy: Chairtab",
        "desc": "How Chairtab handles the information in your salon's tickets.",
        "source": LEGAL_HUB + "privacy/",
    },
    "terms": {
        "label": "Terms of Use",
        "title": "Terms of Use: Chairtab",
        "desc": "The terms for using Chairtab.",
        "source": LEGAL_HUB + "terms/",
    },
}

LEGAL_PENDING = (
    "Chairtab's {label} is published at "
    '<a href="{source}">{source_short}</a>, its permanent home. '
    "Questions: {email}."
)

LEGAL_MIRROR_NOTE = (
    "This document is published at <a href=\"{source}\">{source_short}</a>, which is its "
    "source of truth and where every past version stays readable. The copy above is "
    "mirrored from it."
)

NOT_FOUND = {
    "title": "Page not found: Chairtab",
    "desc": "This page doesn't exist.",
    "h1": "Page not found",
    "lede": "The page you asked for isn't here. Try the {page:home} or {page:support}.",
}
