#!/usr/bin/env python3
"""Build vendingsolutions.io as a static site (no hosting bill, no WordPress).

  python3 build.py          -> dist/  (upload dist/ to any static host: GitHub Pages, Cloudflare Pages, ...)

Edit site.json for phone numbers, socials and LOCATIONS. Each location becomes its own page
(/locations/<slug>/) with LocalBusiness data and a link to its Google reviews, which is what
local search ranks on. Old WordPress URLs (/services/, /find-our-machines/, /schedule-free-consult/)
are kept so existing links and rankings carry over. Content recovered from the Apr 2026 site."""
import html, json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(ROOT, "site.json")))
OUT = os.path.join(ROOT, "dist")
E = html.escape


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def tel(p):
    return "+1" + re.sub(r"\D", "", p)


NAV = [("/", "Home"), ("/services/", "Our Services"), ("/find-our-machines/", "Find Our Machines"),
       ("/vending-machines-florida/", "Florida"), ("/areas-we-serve/", "Areas We Serve"), ("/vending-for-your-business/", "Vending for Your Business"), ("/free-vending-machines-apartments/", "Apartments"), ("/free-vending-machines-offices/", "Offices"), ("/free-vending-machines-warehouses/", "Warehouses"), ("/free-vending-machines-gyms/", "Gyms"), ("/free-vending-machines-hotels/", "Hotels"), ("/free-vending-machines-clinics/", "Clinics"), ("/free-vending-machines-auto-shops/", "Auto Shops"), ("/free-vending-placement-faq/", "Placement FAQ"), ("/partners/", "Partner With Us")]

CITIES = [("miami","Miami","Miami-Dade","bars, nightclubs, apartment towers and warehouses in Miami, Wynwood, Brickell and Miami Beach"),
 ("orlando","Orlando","Orange County","bars, venues, apartment communities and offices around Orlando, International Drive and Winter Park"),
 ("tampa","Tampa","Hillsborough County","bars, venues, offices and warehouses in Tampa, Ybor City, Westshore and St. Petersburg"),
 ("jacksonville","Jacksonville","Duval County","bars, venues, apartment communities and warehouses in Jacksonville, the Beaches and the Southside"),
 ("fort-lauderdale","Fort Lauderdale","Broward County","bars, venues, hotels and marinas in Fort Lauderdale, Las Olas, Wilton Manors and Pompano Beach"),
 ("west-palm-beach","West Palm Beach","Palm Beach County","bars, venues, apartment communities and offices in West Palm Beach, Clematis Street, Lake Worth and Boca Raton"),
 ("st-petersburg","St. Petersburg","Pinellas County","bars, venues, apartment communities and warehouses in St. Petersburg, Downtown, Gulfport and Clearwater"),
 ("hialeah","Hialeah","Miami-Dade County","bars, venues, auto shops and warehouses in Hialeah, Miami Lakes, Opa-locka and Medley")]


def page(path, title, desc, body, schema=None):
    _ven = [(h, t) for h, t in NAV if h.startswith("/free-vending-machines-")]
    nav = "".join(f'<a href="{h}"{" class=on" if h == path else ""}>{t}</a>' for h, t in NAV if (h, t) not in _ven and h != "/vending-for-your-business/")
    _dd = f'<div class="dd"><a href="/vending-for-your-business/"{" class=on" if path == "/vending-for-your-business/" else ""}>Venues &#9662;</a><div class="ddm">' + "".join(f'<a href="{h}"{" class=on" if h == path else ""}>{t}</a>' for h, t in _ven) + '</div></div>'
    nav = nav.replace('<a href="/free-vending-placement-faq/"', _dd + '<a href="/free-vending-placement-faq/"', 1)
    phones = " · ".join(f'<a href="tel:{tel(p)}">{p}</a>' for p in S["phones"])
    social = " ".join(f'<a href="{u}" rel="me">{n.title()}</a>' for n, u in S["social"].items() if u)
    ld = json.dumps(schema or org_schema(), ensure_ascii=False)
    bc = ""
    if path.startswith("/free-vending-machines-") or path in ("/vending-machines-florida/", "/vending-for-your-business/", "/areas-we-serve/"):
        bc = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": S["url"] + "/"},
            {"@type": "ListItem", "position": 2, "name": title.split(" | ")[0], "item": S["url"] + path}]}, ensure_ascii=False) + '</script>'
    chat = f'<script src="{S["chat_widget"]}" defer></script>' if S.get("chat_widget") else ""
    doc = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="google-site-verification" content="j29B47Fj6UGERZCxTyDAtvJj5Cd-KDHJQDj9fVMPzOw" />
<link rel="canonical" href="{S['url']}{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{S['url']}{path}">
<meta property="og:image" content="{S['url']}/assets/hero-vapor.webp">
<meta property="og:image:alt" content="A customer using a Vending Solutions smart vape machine">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{S['url']}/assets/hero-vapor.webp">
<link rel="icon" href="/assets/favicon.svg">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{ld}</script>{bc}
</head><body>
<canvas id="vapor" aria-hidden="true"></canvas><div class="vapor-css" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<header class="top"><a class="brand" href="/"><span class="mark">VS</span> {E(S['name'])}</a>
<nav>{nav}</nav><a class="btn small" href="/schedule-free-consult/">Free Consultation</a></header>
<main>{body}</main>
<footer><div class="cols"><div><b>{E(S['name'])}</b><br>Smart vape vending for bars, venues and businesses across {E(S['area'])}.<br>
<span class="muted">Sale of nicotine products to anyone under 21 is prohibited by Florida law. Proof of age required.</span></div>
<div><b>Contact</b><br>{phones}<br><a href="mailto:{S['email']}">{S['email']}</a></div>
<div><b>Pages</b><br>{'<br>'.join(f'<a href="{h}">{t}</a>' for h, t in NAV)}<br><a href="/how-free-vending-placement-works/">How Free Placement Works</a><br><a href="/schedule-free-consult/">Free Consultation</a></div>
<div><b><a href="/areas-we-serve/">Areas We Serve</a></b><br>{'<br>'.join(f'<a href="/free-vending-machines-{k}/">Vending in {n}</a>' for k, n, *_ in CITIES)}</div></div>
<p class="muted">© 2026 {E(S['name'])} · {E(S['legal'])}. All rights reserved. <a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Terms of Use</a> {social}</p></footer>
<script src="/assets/vapor.js" defer></script>
{chat}
<script>/* auto-refresh: reloads this page when Claude updates it (Adam, Nov 9 2026). Checks every 5 s locally, 60 s on the web. */
(()=>{{const local=/^(127\.|localhost|192\.168\.|10\.|100\.)/.test(location.hostname);let h;const hash=s=>{{let x=0;for(let i=0;i<s.length;i++)x=(x*31+s.charCodeAt(i))|0;return x}};
setInterval(async()=>{{if(document.hidden)return;try{{const r=await fetch(location.href,{{cache:"no-store",credentials:"same-origin"}});if(!r.ok)return;const v=hash(await r.text());
if(h===undefined){{h=v;return}}if(v!==h){{const a=document.activeElement;if(a&&/INPUT|TEXTAREA/.test(a.tagName)&&a.value)return;location.reload()}}}}catch(e){{}}}},local?5000:60000)}})();</script>
</body></html>"""
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(doc)


def org_schema():
    return {"@context": "https://schema.org", "@type": "LocalBusiness", "name": S["name"], "url": S["url"],
            "logo": S["url"] + "/assets/favicon.svg", "image": S["url"] + "/assets/hero-vapor.webp",
            "telephone": [tel(p) for p in S["phones"]], "email": S["email"],
            "areaServed": {"@type": "State", "name": "Florida"},
            "address": {"@type": "PostalAddress", "addressRegion": S["region"], "addressCountry": "US"},
            "description": "Free smart vape vending machines for bars, venues and businesses: installed, stocked and serviced at no cost."}


def cta(text="Order a FREE machine and installation"):
    return f'<section class="cta"><h2>{text}</h2><p>No cost, no stock to hold, no hassle. We handle permits, installation, restocking and support.</p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a></section>'


FEATURES = ["Greatly increased customer retention", "Small footprint: 30 in × 30 in, wall mounted", "Risk-free revenue",
            "Digital touchscreen with an intuitive interface", "Zero cost to you", "Designed to fit any location",
            "Fully managed and serviced", "Digital advertising space for extra revenue", "Built-in age verification"]
STEPS = [("Contact us", "Call, chat or book a free consultation."), ("Order your free unit", "We size and design the machine for your venue."),
         ("Free installation", "We handle permits and install it."), ("Auto replenish", "The machine reports its stock every minute, and we restock automatically."),
         ("Get paid", "You earn revenue with no upfront cost."), ("24/7 customer service", "Our support line answers your customers any time, day or night.")]
FAQ = [("Is this legal at my site?", "Yes. The machines and products comply with all applicable laws, and we take care of all permits at no cost to you. We're fully DBPR compliant."),
       ("How do you prevent underage purchases?", "We take it very seriously. In venues that don't check ID at the door, the machine's built-in age verification is always active. The sale of nicotine products to anyone under 21 is against Florida law."),
       ("What if vaping isn't allowed inside my venue?", "Many of our partners don't allow vaping indoors. Customers buy inside to use outside (and for the next couple of days), and they don't leave early to find a store."),
       ("Does this promote vaping at my site?", "No. It adds convenience for adults who already vape (about 1 in 7 people), which makes your venue more appealing."),
       ("Do I have to fill the machine or hold stock?", "No. A zero-cost service agreement is included. The machine's telemetry reports stock levels every minute, which triggers automatic restocking."),
       ("Which vapes do you stock?", "We tailor the selection to your clientele, and we're happy to stock what your customers ask for."),
       ("What if something goes wrong with a purchase?", "Customers can reach our support line 24/7. Most issues, including refunds, are resolved on the spot.")]

# TODO(Adam): answers below marked UNCONFIRMED are drafts. Only the zero-cost/installed/serviced/24-7/DBPR/age-check
# claims come from the existing live site. Confirm each UNCONFIRMED line before relying on it.
PLACEMENT_FAQ = [
    ("How does free vending machine placement work?",
     "You contact us by phone, chat or the free consultation form. We recommend a machine that fits your venue, then we handle permits and installation at no cost to you. The machine is a compact, wall-mounted unit (30 in x 30 in)."),
    # TODO(Adam): UNCONFIRMED - typical time from first contact to install ("about X days"). Not stated on page; add once confirmed.
    ("Does it really cost the host location nothing?",
     "Yes. There is no equipment cost, no stock to buy and no staff time. A zero-cost service agreement is included."),
    # TODO(Adam): UNCONFIRMED - any contract length, exit/removal terms, exclusivity. Page says only "zero-cost service agreement".
    ("What does the host location get?",
     "Revenue from the machine with no upfront cost and no risk, a new convenience that keeps customers at your venue longer, and optional digital advertising on the touchscreen to promote your specials and events."),
    # TODO(Adam): UNCONFIRMED - the exact revenue share (percent/how paid/how often). Site says only "a share of the revenue". Open question: what "50% passive income" means for a partner.
    ("Who services and restocks the machine?",
     "We do. All repairs, cleaning and upkeep are included. The machine reports its stock levels every minute, which triggers automatic restocking, so you never fill it or hold stock."),
    # TODO(Adam): UNCONFIRMED - who physically restocks (own staff vs contractor) and typical response time for a fault.
    ("What if something goes wrong with the machine or a purchase?",
     "Our support line and live chat answer 24/7. Customers can get help right away, including refunds for a failed purchase, so your staff never has to deal with it."),
    ("Is it legal and age-restricted?",
     "Yes. We handle all permits at no cost to you and are DBPR compliant. The machine has built-in age verification, and sales of nicotine products to anyone under 21 are against Florida law."),
    ("What happens after I send the contact form?",
     "We receive your message right away and contact you by the phone number or email you gave. We talk through your venue and goals, with no cost and no obligation, and recommend the right setup."),
    # TODO(Adam): UNCONFIRMED - how fast we reply ("same day", "within 1 business day"). Site says only "We'll be contacting you soon".
    ("Where do you place machines?",
     "We serve bars, venues and businesses across South Florida."),
    # TODO(Adam): UNCONFIRMED - minimum foot traffic / venue types / counties not served.
]


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    feats = "".join(f"<li>{f}</li>" for f in FEATURES)
    steps = "".join(f'<div class="step"><span>Step {i:02d}</span><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(STEPS, 1))
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

    page("/", f"{S['name']} | Free Smart Vape Vending Machines in {S['area']}",
         "Add a new revenue stream at zero cost. Free smart vape vending machines for bars and venues across South Florida: installed, stocked and serviced for free, with 24/7 customer support.",
         f"""<section class="hero"><div class="in"><p class="kicker">Smart vape vending · {E(S['area'])}</p>
<h1>Take advantage of a new revenue stream for <em>zero cost</em></h1>
<p class="lead">We install, stock and service a smart vending machine at your location for free. You earn. Your customers stay longer.</p>
<div class="row"><a class="btn" href="/schedule-free-consult/">Order FREE Now</a><a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></div></div><div class="hero-pic"><img src="/assets/hero-vapor.webp" width="900" height="1001" alt="A customer using a Vending Solutions smart vape machine" fetchpriority="high"></div></section>
<section class="cards3">
<div class="card"><h3>Full installation and maintenance</h3><p>We size and design the machine for your business, install it, and service it for free.</p><a href="/services/">Learn more →</a></div>
<div class="card"><h3>Advanced vending machine</h3><p>A smart machine with products that keep customers at your location longer and bring new ones in.</p><a href="/services/">Learn more →</a></div>
<div class="card"><h3>Real-time advertising</h3><p>The touchscreen plays your videos and pictures to promote events, menu items and more.</p><a href="/services/">Learn more →</a></div></section>
<section class="split"><div><h2>South Florida's smart vape vending partner</h2><ul class="ticks">{feats}</ul></div>
<div class="panel"><h3>Always on</h3><p>Every machine reports its stock every minute, restocks automatically, and is backed by a 24/7 customer support line.</p></div></section>
<section><h2 class="c">How it works</h2><img class="flow" src="/assets/process-flow.webp" width="750" height="853" loading="lazy" alt="How it works: contact us, order your free unit, book free installation, auto replenishment, get paid, 24/7 customer service. It couldn't be any easier!"></section>
<section class="faq"><h2 class="c">Frequently asked questions</h2>{faq}<p class="c">More answers: <a href="/free-vending-placement-faq/">free placement FAQ</a> · <a href="/vending-machines-florida/">Vending machines in Florida</a></p></section>
{cta()}""", schema=[org_schema(), faq_ld])

    page("/services/", f"Services | {S['name']}",
         "Free installation, full maintenance, smart vending machines with age verification, and touchscreen advertising for your venue.",
         """<section class="head"><h1>Vending solutions tailored to your venue</h1><p class="lead">State-of-the-art vending that adds convenience for your customers and revenue for you, with nothing to manage.</p></section>
<section class="cards3">
<div class="card"><h3>Full installation and maintenance</h3><p>All repairs, cleaning and upkeep are included, and emergency service is available around the clock to keep downtime near zero. We also handle the permits.</p></div>
<div class="card"><h3>Advanced vending machine</h3><p>A compact, wall-mounted smart machine (30 in × 30 in) with a touchscreen, card payments and built-in age verification. Stock levels are reported every minute, so it's never empty.</p></div>
<div class="card"><h3>Real-time advertising</h3><p>Use the screen to promote your specials, events and menu, or earn extra from digital ad space.</p></div></section>
<section class="split"><div><h2>24/7 customer support</h2><p>Every machine is backed by our support line and live chat. Customers get help immediately, including refunds for a failed purchase, so your staff never has to deal with it.</p></div>
<div class="panel"><h3>Zero cost, zero risk</h3><p>No equipment cost, no stock to buy, no staff time. You get a share of the revenue.</p></div></section>""" + cta())

    locs = S.get("locations") or []
    loc_html = "".join(
        f'<a class="loc" href="/locations/{slug(l["name"])}/"><b>{E(l["name"])}</b><span>{E(l.get("city", ""))}</span>'
        f'{"<em>★ " + str(l["rating"]) + "</em>" if l.get("rating") else ""}</a>' for l in locs)
    page("/find-our-machines/", f"Find Our Machines | {S['name']}",
         "Find a Vending Solutions machine near you in South Florida, or contact us for the nearest location.",
         f"""<section class="head"><h1>Find our machines</h1><p class="lead">Looking for the nearest machine? Call, chat or email us and we'll point you to it.</p>
<p class="contact">{" · ".join(f'<a href="tel:{tel(p)}">{p}</a>' for p in S['phones'])} · <a href="mailto:{S['email']}">{S['email']}</a></p></section>
{f'<section><div class="locs">{loc_html}</div></section>' if locs else ''}
<section class="split"><div><h2>Want a machine at your location?</h2><p>We offer free installation and maintenance. We handle everything from setup to restocking, so it's hassle-free for you and your customers.</p></div></section>""" + cta())

    for l in locs:   # one page per location: what local search and review links rank on
        ls = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": f"{S['name']} at {l['name']}",
              "url": f"{S['url']}/locations/{slug(l['name'])}/", "telephone": tel(S["phones"][0]),
              "address": {"@type": "PostalAddress", "streetAddress": l.get("address", ""), "addressLocality": l.get("city", ""),
                          "addressRegion": S["region"], "addressCountry": "US"}}
        if l.get("rating") and l.get("review_count"):
            ls["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": l["rating"], "reviewCount": l["review_count"]}
        page(f"/locations/{slug(l['name'])}/", f"Vape vending at {l['name']}, {l.get('city', '')} | {S['name']}",
             f"Smart vape vending machine at {l['name']} in {l.get('city', '')}. 21+ with ID. 24/7 support.",
             f"""<section class="head"><h1>{E(l['name'])}</h1><p class="lead">{E(l.get('address', ''))} {E(l.get('city', ''))}</p>
{f'<p><a class="btn" href="{l["reviews_url"]}">See reviews on Google</a></p>' if l.get('reviews_url') else ''}
{f'<p><a class="btn ghost" href="{l["maps_url"]}">Directions</a></p>' if l.get('maps_url') else ''}</section>""", schema=ls)


    pfaq = "".join(f"<details open><summary>{q}</summary><p>{a}</p></details>" for q, a in PLACEMENT_FAQ)
    pfaq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in PLACEMENT_FAQ]}
    page("/free-vending-placement-faq/", f"Free Vending Machine Placement FAQ | {S['name']}",
         "How free vending machine placement works in South Florida: what the host location gets, who services the machine, and what happens after you contact us.",
         f"""<section class="head"><h1>Free vending placement: your questions answered</h1><p class="lead">How it works, what your location gets, and who keeps the machine running.</p></section>
<section class="faq">{pfaq}</section>
<section class="split"><div><p>Looking for a machine in your area? See <a href="/vending-machines-florida/">free vending machines for Florida businesses</a>, or return to the <a href="/">homepage</a>.</p></div></section>""" + cta(), schema=[org_schema(), pfaq_ld])

    _g = lambda h, items: f'<section class="split"><div><h2>{h}</h2><ul>' + "".join(f"<li>{i}</li>" for i in items) + '</ul></div></section>'
    page("/how-free-vending-placement-works/", f"How Free Vending Placement Works: A Guide for Businesses | {S['name']}",
         "A plain guide to free vending machine placement in South Florida: what free means, what your business provides, what Vending Solutions handles, and what happens after you contact us.",
         f"""<section class="head"><h1>How free vending placement works</h1><p class="lead">A plain guide for business owners and managers: what "free" means, what you provide, what we handle, and what happens after you get in touch.</p>
<p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a> <a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></p></section>
<section class="split"><div><h2>What "free placement" means</h2><p>We place a smart vending machine at your business at zero cost to you. There is no equipment cost, no stock to buy and no staff time. A zero-cost service agreement is included, and your business earns a share of the revenue with no upfront cost and no risk.</p><p>The machine is a compact unit, 30 in x 30 in, mounted on the wall. It has a digital touchscreen with an intuitive interface and built-in age verification, and it is designed to fit any location.</p></div></section>
""" + _g("What your business provides", ["A spot for the machine. Because it is wall mounted and only 30 in x 30 in, it does not need much room.", "Your customers. A machine at your venue gives them a new convenience and keeps them there longer.", "A conversation with us first. We talk through your venue and your goals so we can recommend the right setup."]) + _g("What Vending Solutions handles", ["Permits, at no cost to you. We are DBPR compliant.", "Sizing and designing the machine for your venue, then free installation.", "Restocking. The machine reports its stock every minute, and that triggers automatic restocking, so you never fill it or hold stock.", "Repairs, cleaning and upkeep, all included.", "Customer service. Our support line and live chat answer 24/7, including refunds for a failed purchase, so your staff never has to deal with it.", "Age checks. The built-in age verification is always active, and the sale of nicotine products to anyone under 21 is against Florida law.", "Choosing what to stock, tailored to your customers."]) + f"""
<section class="split"><div><h2>What happens, step by step</h2><ol>{"".join(f"<li><b>{a}.</b> {b}</li>" for a, b in STEPS)}</ol></div></section>
<section class="split"><div><h2>Timelines</h2><p>We do not promise a set number of days on this page. After you send the form, we get your message right away and contact you by the phone number or email you gave. Call us for where your location stands.</p></div></section>
<section class="split"><div><h2>What you earn</h2><p>Your business earns a share of the revenue from the machine. Optional digital advertising on the touchscreen can add extra revenue and promote your specials and events.</p></div></section>
<section class="split"><div><h2>Where we place machines</h2><p>We serve bars, venues and businesses across South Florida. See <a href="/vending-for-your-business/">vending for your business</a> to pick your venue type, <a href="/vending-machines-florida/">free vending machines in Florida</a>, or the <a href="/free-vending-placement-faq/">free placement FAQ</a> for quick answers.</p></div></section>""" + cta(), schema=[org_schema()])

    page("/vending-machines-florida/", f"Free Vending Machines in Florida for Businesses | {S['name']}",
         "Florida bars, venues and businesses: get a smart vending machine placed free. We handle permits, installation, restocking and 24/7 support across South Florida.",
         f"""<section class="head"><h1>Free vending machines for Florida businesses</h1><p class="lead">Bars, venues and businesses across {E(S['area'])} can host a smart vending machine at zero cost. We install, stock and service it. You earn.</p>
<p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a> <a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></p></section>
<section class="cards3">
<div class="card"><h3>No cost to you</h3><p>No equipment cost, no stock to buy, no staff time. A zero-cost service agreement is included, and you get a share of the revenue.</p></div>
<div class="card"><h3>Permits and installation</h3><p>We take care of all permits and install a compact, wall-mounted smart machine (30 in × 30 in). We are DBPR compliant.</p></div>
<div class="card"><h3>Serviced and restocked</h3><p>The machine reports its stock every minute and restocks automatically. Repairs, cleaning and upkeep are included.</p></div></section>
<section class="split"><div><h2>Built for Florida venues</h2><ul class="ticks"><li>Built-in age verification, always active. Sales of nicotine products to anyone under 21 are against Florida law.</li><li>24/7 customer support line and live chat, including refunds for a failed purchase.</li><li>Touchscreen advertising to promote your specials and events.</li></ul></div>
<div class="panel"><h3>Where we serve</h3><p>We serve bars, venues and businesses across {E(S['area'])}. Not sure we cover you? Call or send the form and we will tell you.</p></div></section>
<section class="split"><div><h2>Florida cities we serve</h2><p>{" · ".join(f'<a href="/free-vending-machines-{k}/">{n}</a>' for k, n, *_ in CITIES)}</p></div></section>
<section class="split"><div><h2>Questions first?</h2><p>Read the <a href="/free-vending-placement-faq/">free vending placement FAQ</a> for how it works, who services the machine and what happens after you contact us, or go back to the <a href="/">Vending Solutions homepage</a>.</p></div></section>""" + cta())

    VENUES = [
     ("apartments", "Apartment Communities", "Free Vending Machines for Apartment Communities",
      "Free vending machine placement for apartment communities in South Florida: no cost to property managers, installed, stocked and serviced, with revenue share.",
      "Give residents a convenient, always-on machine in the lobby, clubhouse or mail room, and give your property a new amenity at zero cost.",
      ["Residents get 24/7 convenience without leaving the property.", "Compact 30 in × 30 in wall-mounted unit fits a lobby, clubhouse, mail room or laundry area.", "No cost to the association or management company, and you earn a share of the revenue."],
      "Property managers, HOAs and community owners"),
     ("offices", "Office Buildings", "Free Vending Machines for Office Buildings",
      "Free vending machine placement for office buildings in South Florida: zero cost to the landlord or tenant, full service and restocking, revenue share.",
      "Keep tenants and staff happy with an on-site machine in the lobby or break room. We install, stock and maintain it. You pay nothing.",
      ["On-site convenience for tenants, staff and visitors, at any hour.", "Compact 30 in × 30 in wall-mounted unit, so it takes almost no floor space.", "No equipment cost, no stock to buy and no staff time. You earn a share of the revenue."],
      "Building managers, landlords and office tenants"),
     ("warehouses", "Warehouses and Factories", "Free Vending Machines for Warehouses and Factories",
      "Free vending machine placement for warehouses and factories in South Florida: round-the-clock access for every shift, zero cost, full service, revenue share.",
      "Give every shift, including nights and weekends, an on-site machine. We install, restock and service it at no cost to you.",
      ["Round-the-clock access for day, evening and overnight shifts.", "Compact 30 in × 30 in wall-mounted unit fits a break room or loading-area entrance.", "No cost to you: we handle permits, installation, restocking and repairs, and you earn a share of the revenue."],
      "Facility managers, plant managers and warehouse operators"),
     ("gyms", "Gyms and Fitness Centers", "Free Vending Machines for Gyms and Fitness Centers",
      "Free vending machine placement for gyms and fitness centers in South Florida: zero cost, installed, stocked and serviced, with revenue share.",
      "Give members a convenient on-site machine by the front desk or locker rooms, and give your gym a new revenue stream at zero cost to you.",
      ["Convenience for members from the early-morning rush to late-night closing.", "Compact 30 in × 30 in wall-mounted unit fits a lobby, hallway or locker-room entrance.", "No cost to you: we handle permits, installation, restocking and repairs, and you earn a share of the revenue."],
      "Gym owners, franchise managers and fitness studio operators"),
     ("hotels", "Hotels and Resorts", "Free Vending Machines for Hotels and Resorts",
      "Free vending machine placement for hotels and resorts in South Florida: 24/7 guest convenience, zero cost to the property, full service, revenue share.",
      "Give guests an always-on machine in the lobby, hallway alcove or pool area, with no cost, no staffing and nothing for your team to restock.",
      ["Guests get 24/7 convenience, including late arrivals and weekends.", "Compact 30 in × 30 in wall-mounted unit fits a lobby, ice-machine alcove or pool-deck entrance.", "No equipment cost, no stock to buy and no staff time. You earn a share of the revenue."],
      "Hotel owners, general managers and resort operators"),
     ("clinics", "Medical Clinics", "Free Vending Machines for Medical Clinics",
      "Free vending machine placement for medical clinics and urgent care in South Florida: zero cost to the practice, full service and restocking, revenue share.",
      "Offer patients and staff an on-site machine in the waiting area or break room. We install, stock and maintain it at no cost to your practice.",
      ["On-site convenience for patients, visitors and staff during long waits and long shifts.", "Compact 30 in × 30 in wall-mounted unit takes almost no floor space in a waiting room or staff area.", "No cost to you: we handle permits, installation, restocking and repairs, and you earn a share of the revenue."],
      "Practice managers, clinic owners and urgent care operators"),
     ("auto-shops", "Auto Shops", "Free Vending Machines for Auto Shops and Service Centers",
      "Free vending machine placement for auto repair shops and service centers in South Florida: zero cost, full service, revenue share.",
      "Give customers waiting on a repair something to do, and your shop a new revenue stream, with a machine we install, stock and service for free.",
      ["Customers in the waiting room get on-site convenience while their car is in the bay.", "Compact 30 in × 30 in wall-mounted unit fits a waiting room or service-counter wall.", "No equipment cost, no stock to buy and no staff time. You earn a share of the revenue."],
      "Shop owners, service managers and dealership service centers"),
    ]
    for key, label, h1, mdesc, lead, pts, who in VENUES:
        path = f"/free-vending-machines-{key}/"
        others = " · ".join(f'<a href="/free-vending-machines-{k}/">{l}</a>' for k, l, *_ in VENUES if k != key)
        lis = "".join(f"<li>{p}</li>" for p in pts)
        page(path, f"{h1} | {S['name']}", mdesc,
             f"""<section class="head"><h1>{h1}</h1><p class="lead">{lead}</p>
<p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a> <a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></p></section>
<section class="cards3">
<div class="card"><h3>No cost to you</h3><p>No equipment cost, no stock to buy, no staff time. A zero-cost service agreement is included, and you get a share of the revenue.</p></div>
<div class="card"><h3>Permits and installation</h3><p>We take care of all permits and install the machine. We are DBPR compliant.</p></div>
<div class="card"><h3>Serviced and restocked</h3><p>The machine reports its stock every minute and restocks automatically. Repairs, cleaning and upkeep are included.</p></div></section>
<section class="split"><div><h2>Made for {label.lower()}</h2><ul class="ticks">{lis}</ul></div>
<div class="panel"><h3>Who this is for</h3><p>{who} across {E(S['area'])}. Not sure we cover you? Call or send the form and we will tell you.</p></div></section>
<section class="split"><div><h2>More information</h2><p>Read the <a href="/free-vending-placement-faq/">free vending placement FAQ</a>, see <a href="/vending-machines-florida/">free vending machines in Florida</a>, or see placement for: {others}.</p></div></section>""" + cta())

    _order = ["gyms", "hotels", "clinics", "auto-shops", "apartments", "offices", "warehouses"]
    _vm = {v[0]: v for v in VENUES}
    _cards = "".join(f'<div class="card"><h3>{_vm[k][1]}</h3><p>{_vm[k][4]}</p><p><a href="/free-vending-machines-{k}/">Vending for {_vm[k][1].lower()} &rarr;</a></p></div>' for k in _order)
    _hub_ld = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Free smart vending machine placement and service",
               "name": "Vending for Your Business", "url": S["url"] + "/vending-for-your-business/",
               "provider": {"@type": "LocalBusiness", "name": S["name"], "url": S["url"], "telephone": [tel(p) for p in S["phones"]]},
               "areaServed": {"@type": "State", "name": "Florida"},
               "audience": {"@type": "BusinessAudience", "audienceType": "Gyms, hotels, clinics, auto shops, apartment communities, offices and warehouses"},
               "description": "Smart vending machines installed, stocked and serviced at no cost to your business, with a share of the revenue.",
               "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Vending by venue type", "itemListElement": [
                   {"@type": "Offer", "itemOffered": {"@type": "Service", "name": f"Free vending machines for {_vm[k][1].lower()}", "url": S["url"] + f"/free-vending-machines-{k}/"}} for k in _order]}}
    page("/vending-for-your-business/", f"Vending for Your Business: Gyms, Hotels, Clinics and More | {S['name']}",
         "Free smart vending machines for gyms, hotels, clinics, auto shops, apartments, offices and warehouses in South Florida. Pick your venue type to see how it works.",
         f"""<section class="head"><h1>Vending for your business</h1><p class="lead">We install, stock and service a smart vending machine at zero cost to you, and you earn a share of the revenue. Pick your type of business.</p>
<p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a> <a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></p></section>
<section class="cards3">{_cards}</section>
<section class="split"><div><h2>Not on the list?</h2><p>Bars and other venues are welcome too. Read <a href="/how-free-vending-placement-works/">how free vending placement works</a>, the <a href="/free-vending-placement-faq/">free vending placement FAQ</a>, see <a href="/vending-machines-florida/">free vending machines in Florida</a>, or call or send the form and we will tell you what fits.</p></div></section>""" + cta(), schema=[org_schema(), _hub_ld])

    _acards = "".join(f'<div class="card"><h3>{n}, {E(co)}</h3><p>Free smart vending placement for {E(ar)}.</p><p><a href="/free-vending-machines-{k}/">Vending in {n} &rarr;</a></p></div>' for k, n, co, ar in CITIES)
    _area_ld = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Free smart vending machine placement and service",
               "name": "Areas We Serve", "url": S["url"] + "/areas-we-serve/",
               "provider": {"@type": "LocalBusiness", "name": S["name"], "url": S["url"], "telephone": [tel(p) for p in S["phones"]]},
               "areaServed": [{"@type": "City", "name": c[1]} for c in CITIES]}
    page("/areas-we-serve/", f"Areas We Serve: Free Vending Machines Across Florida | {S['name']}",
         "Cities we serve across Florida: Miami, Orlando, Tampa, Jacksonville, Fort Lauderdale, West Palm Beach, St. Petersburg and Hialeah. Pick your city for free vending placement.",
         f"""<section class="head"><h1>Areas we serve</h1><p class="lead">We install, stock and service smart vending machines at zero cost to your business, and you earn a share of the revenue. Pick your city.</p>
<p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a> <a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></p></section>
<section class="cards3">{_acards}</section>
<section class="split"><div><h2>Don't see your city?</h2><p>Call or send the form and we will tell you if we can reach you. See also <a href="/vending-machines-florida/">free vending machines in Florida</a>, <a href="/vending-for-your-business/">vending by venue type</a> and the <a href="/free-vending-placement-faq/">placement FAQ</a>.</p></div></section>""" + cta(), schema=[org_schema(), _area_ld])

    for ck, cn, county, areas in CITIES:
        others = " · ".join(f'<a href="/free-vending-machines-{k}/">{n}</a>' for k, n, *_ in CITIES if k != ck)
        page(f"/free-vending-machines-{ck}/", f"Free Vending Machines in {cn}, FL | {S['name']}",
             f"Free smart vending machine placement in {cn}, Florida: zero cost to {cn} bars, venues and businesses. We install, stock and service it, and you earn a revenue share.",
             f"""<section class="head"><h1>Free vending machines in {cn}, Florida</h1><p class="lead">Host a smart vending machine at your {cn} location at zero cost. We install, stock and service it. You earn a share of the revenue.</p>
<p><a class="btn" href="/schedule-free-consult/">Order FREE Now</a> <a class="btn ghost" href="tel:{tel(S['phones'][0])}">Call {S['phones'][0]}</a></p></section>
<section class="cards3">
<div class="card"><h3>No cost to you</h3><p>No equipment cost, no stock to buy, no staff time. A zero-cost service agreement is included, and you get a share of the revenue.</p></div>
<div class="card"><h3>Permits and installation</h3><p>We take care of all permits and install the machine. We are DBPR compliant.</p></div>
<div class="card"><h3>Serviced and restocked</h3><p>The machine reports its stock every minute and restocks automatically. Repairs, cleaning and upkeep are included.</p></div></section>
<section class="split"><div><h2>Vending service for {cn} businesses</h2><ul class="ticks"><li>Placement for {areas}.</li><li>Built-in age verification, always active. Sales of nicotine products to anyone under 21 are against Florida law.</li><li>24/7 customer support line and live chat for your customers.</li></ul></div>
<div class="panel"><h3>Serving {cn} and {county}</h3><p>Not sure we cover your {cn} address? Call or send the form and we will tell you.</p></div></section>
<section class="split"><div><h2>More information</h2><p>Read the <a href="/free-vending-placement-faq/">free vending placement FAQ</a>, see <a href="/vending-machines-florida/">free vending machines in Florida</a>, or see other cities: {others}.</p></div></section>""" + cta())

    page("/partners/", f"Partner With Us | {S['name']}",
         "Partner with Vending Solutions: 24/7 AI customer service, live machine monitoring, automatic restocking and monthly reporting for vending operators and venues.",
         """<section class="head"><h1>Partner with us</h1><p class="lead">Our infrastructure is our edge. Plug your machines or venues into the same system that runs ours.</p></section>
<section class="cards3">
<div class="card"><h3>24/7 customer service</h3><p>A support line and live chat that never sleep. Every call becomes a ticket, refunds are handled on the spot, and owners get a daily summary.</p></div>
<div class="card"><h3>Live machine monitoring</h3><p>Stock, sales and machine health in real time, with alerts before a machine goes empty or offline.</p></div>
<div class="card"><h3>Reporting you can trust</h3><p>Monthly reports covering sales, refunds, support calls and response times, per machine and per location.</p></div></section>""" + cta("Let's talk partnership"))

    page("/schedule-free-consult/", f"Schedule a Free Consultation | {S['name']}",
         "Book a free consultation to get a smart vape vending machine installed at your venue at no cost.",
         f"""<section class="head"><h1>Schedule your free consultation</h1><p class="lead">Tell us about your venue. We'll learn your goals and recommend the right setup, at no cost and with no obligation.</p></section>
<section class="formwrap"><form id="consult" class="form">
<label>What do you need?<select name="kind"><option value="placement">A free machine for my venue</option><option value="callback">Please call me back</option><option value="question">I have a question</option></select></label>
<label>Name<input name="name" required autocomplete="name"></label>
<label>Venue / business name<input name="business" autocomplete="organization"></label>
<label>City<input name="city" autocomplete="address-level2"></label>
<label>Phone number<input name="phone" type="tel" autocomplete="tel"></label>
<label>Email<input name="email" type="email" autocomplete="email"></label>
<label>Message<textarea name="message" rows="5"></textarea></label>
<input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<button class="btn" type="submit">Send</button>
<p id="consult-msg" class="muted" role="status"></p>
<p class="muted">Prefer to talk? Call <a href="tel:{tel(S['phones'][0])}">{S['phones'][0]}</a>.</p></form>
<script>
document.getElementById("consult").addEventListener("submit", async (e) => {{
  e.preventDefault(); const f = e.target, msg = document.getElementById("consult-msg"), b = f.querySelector("button");
  const d = Object.fromEntries(new FormData(f).entries());
  if (!d.phone && !d.email) {{ msg.textContent = "Please add a phone number or email so we can reach you."; return; }}
  b.disabled = true; msg.textContent = "Sending...";
  try {{
    const r = await fetch("{S['api_base']}/cs/inquiry", {{method: "POST", headers: {{"Content-Type": "application/json"}}, body: JSON.stringify(d)}});
    if (!r.ok) throw new Error(r.status);
    f.reset(); msg.textContent = "Thank you for reaching out! We'll be contacting you soon.";
  }} catch (err) {{
    msg.innerHTML = 'Something went wrong. Please call us or email <a href="mailto:{S['email']}">{S['email']}</a>.';
  }} finally {{ b.disabled = false; }}
}});
</script></section>""")


    _upd = "December 14, 2026"
    page("/privacy/", f"Privacy Policy | {S['name']}",
         "How Vending Solutions handles the information you send through our contact form, phone and chat, and what card-payment vending machines collect.",
         f"""<section class="head"><h1>Privacy Policy</h1><p class="lead">Plain-language summary of what we collect and why. Last updated {_upd}.</p></section>
<section class="split"><div>
<h2>Who we are</h2><p>{E(S['name'])} is operated by {E(S['legal'])} in {E(S['area'])}. Questions about this page: <a href="mailto:{S['email']}">{S['email']}</a>.</p>
<h2>Information from our contact form, phone and chat</h2>
<p>When you send the consultation or "free machine" form we receive what you type: your name, business name, city, phone number, email address, the kind of request, and your message. If you call or use the chat, we receive what you tell us. We use it only to answer you, set up a machine at your location, and follow up on your request.</p>
<p>Form messages are delivered to our business email and to our internal support inbox. We do not sell your information and we do not rent it to anyone. We share it only with people who help us serve you (for example, a technician installing a machine) and when the law requires it.</p>
<h2>Card-payment vending machines</h2>
<p>Our machines accept card and mobile payments through a third-party payment terminal. Your card number is read by the payment terminal and processed by the payment provider. We never see or store your full card number or security code. We do receive sales records: what was bought, the amount, the time, the machine, and a refund status if you ask for one. These records are not linked to your name unless you contact us for a refund or support.</p>
<p>Machines also report their own status to us (power, connection, stock levels) so we can keep them running.</p>
<h2>Age verification</h2><p>Nicotine products are sold only to people 21 or older, with proof of age. Do not send us information about anyone under 21.</p>
<h2>Cookies and website data</h2><p>This site does not use advertising trackers. Our host and chat tool may keep ordinary technical logs such as IP address and browser type to keep the service working and secure.</p>
<h2>How long we keep it</h2><p>We keep inquiry details while we are working with you and for a reasonable time afterward, then delete or archive them. Sales records are kept as needed for accounting, tax and refund purposes.</p>
<h2>Your choices</h2><p>You can ask us to see, correct or delete the information you sent us, or to stop contacting you, by emailing <a href="mailto:{S['email']}">{S['email']}</a>.</p>
<h2>Children</h2><p>Our site and machines are for adults. We do not knowingly collect information from anyone under 18.</p>
<h2>Changes</h2><p>If we change this policy we will update the date above. See also our <a href="/terms/">Terms of Use</a>.</p>
</div></section>""")

    page("/terms/", f"Terms of Use | {S['name']}",
         "Terms for using the Vending Solutions website, contact form and card-payment vending machines, including age rules, refunds and free placement.",
         f"""<section class="head"><h1>Terms of Use</h1><p class="lead">The simple rules for using our website and machines. Last updated {_upd}.</p></section>
<section class="split"><div>
<h2>Using this website</h2><p>This site, vendingsolutions.io, is run by {E(S['legal'])} ("we", "us"). By using it you agree to these terms. Information here is general and may change. Submitting the contact form does not create a contract; it only asks us to contact you.</p>
<h2>Free machine placement</h2><p>Free placement is offered to qualifying locations in our service area. Details such as machine type, location and any placement agreement are confirmed with you directly before anything is installed. We may decline a location.</p>
<h2>Buying from our machines</h2>
<p>Machines accept card and mobile payments. Prices are shown on the machine. You must be 21 or older, with valid proof of age, to buy nicotine or vape products; sale to anyone under 21 is prohibited by Florida law. We may refuse a sale and may block purchases we cannot verify.</p>
<p>Products are sold as shown. If a machine charges you and does not dispense, or a product is faulty, contact us at <a href="mailto:{S['email']}">{S['email']}</a> or the support line on the machine with the machine location, time and amount, and we will refund or replace it.</p>
<h2>Acceptable use</h2><p>Do not damage, tamper with or break into a machine, use stolen cards, or misuse the website or form (spam, false information, automated attacks). We may report misuse to the authorities.</p>
<h2>No warranty and limits</h2><p>The site and machines are provided "as is" and may sometimes be unavailable. To the fullest extent the law allows, our liability is limited to the amount you paid for the product or service in question.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of the State of Florida.</p>
<h2>Changes and contact</h2><p>We may update these terms; the date above shows the latest version. Questions: <a href="mailto:{S['email']}">{S['email']}</a>. See also our <a href="/privacy/">Privacy Policy</a>.</p>
</div></section>""")

    # Branded 404 (same header/menu/footer via page()); rendered then moved to 404.html, noindex
    page("/page-not-found/", f"Page Not Found | {S['name']}", "Sorry, that page could not be found. Head back to the Vending Solutions homepage, Florida page or FAQ.",
         """<section class="hero"><div class="in"><h1>Page not found</h1>
<p>Sorry, we couldn't find that page. It may have moved or the link may be mistyped. Here are some good places to go next:</p>
<div class="row"><a class="btn" href="/">Home</a><a class="btn" href="/vending-machines-florida/">Florida</a><a class="btn" href="/free-vending-placement-faq/">FAQ</a></div>
<p class="muted">Need a hand? Call us or <a href="/schedule-free-consult/">book a free consultation</a>.</p></div></section>""")
    _d = os.path.join(OUT, "page-not-found")
    _h = open(os.path.join(_d, "index.html")).read()
    _h = _h.replace(f'<link rel="canonical" href="{S["url"]}/page-not-found/">', '<meta name="robots" content="noindex">')
    open(os.path.join(OUT, "404.html"), "w").write(_h)
    shutil.rmtree(_d)
    urls = ["/", "/services/", "/find-our-machines/", "/partners/", "/free-vending-placement-faq/", "/vending-machines-florida/", "/vending-for-your-business/", "/areas-we-serve/", "/how-free-vending-placement-works/", "/free-vending-machines-apartments/", "/free-vending-machines-offices/", "/free-vending-machines-warehouses/", "/free-vending-machines-gyms/", "/free-vending-machines-hotels/", "/free-vending-machines-clinics/", "/free-vending-machines-auto-shops/", "/schedule-free-consult/", "/privacy/", "/terms/"] + [f"/free-vending-machines-{c[0]}/" for c in CITIES] + \
           [f"/locations/{slug(l['name'])}/" for l in locs]
    open(os.path.join(OUT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{S['url']}{u}</loc></url>" for u in urls) + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {S['url']}/sitemap.xml\n")
    open(os.path.join(OUT, "CNAME"), "w").write(S["url"].split("//")[1] + "\n")
    print(f"built {len(urls)} pages into {OUT}")


if __name__ == "__main__":
    build()
