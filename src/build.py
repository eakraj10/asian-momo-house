"""Build the Asian Momo House site. Run from the repo root:  python3 src/build.py
Edits: menu & prices -> src/menu.json · design -> src/styles.css · behaviour -> site.js
Writes the HTML pages, sitemap.xml and robots.txt into the repo root (served by GitHub Pages)."""
from pathlib import Path
from html import escape
from datetime import date
import json, re
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
BASE = 'https://asianmomohousetruck.com'
TODAY = date.today().isoformat()

# ---------- Verified business facts (confirmed by the owner 2026-11-23) ----------
NAME = 'Asian Momo House'
STREET, CITY, REGION, ZIP = '153 E Fremont Ave', 'Sunnyvale', 'CA', '94087'
PHONE, PHONE_TXT = 'tel:+14089008359', '(408) 900-8359'
GEO = (37.35283, -122.03117)  # Google listing pin (as used by Google Maps directions); confirm in Business Profile
GMAPS = 'https://maps.google.com/?cid=3130326581011379925'
DIRECTIONS = 'https://www.google.com/maps/dir/?api=1&destination=Asian+Momo+House,+153+E+Fremont+Ave,+Sunnyvale,+CA+94087'
DOORDASH = 'https://www.doordash.com/en/store/asian-momo-house-sunnyvale-678480/'
UBER = 'https://www.ubereats.com/store/asian-momo-house/AxZU5n6cRjyCv6NvXXw7lw'
INSTAGRAM = 'https://www.instagram.com/asianmomohouse/'
FACEBOOK = 'https://www.facebook.com/people/Asian-Momo-House/61553813893345/'
YELP = 'https://www.yelp.com/biz/asian-momo-house-sunnyvale-6'
HOURS_TXT = 'Tue–Sun 10:30 AM–10 PM · Closed Monday'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
OPEN_DAYS = DAYS[1:]

# ---------- Tracking & integrations: leave blank until you have real values ----------
GA4_ID = ''            # 'G-XXXXXXXXXX' from Google Analytics > Admin > Data streams
GSC_TOKEN = ''         # not needed: Search Console is already verified by a GoDaddy DNS record
BING_TOKEN = ''        # Bing Webmaster Tools "HTML meta tag" content value (or import from Search Console)
CATERING_EMAIL = 'asianmomohouse@gmail.com'  # confirmed by the owner 2026-12-19
# FormSubmit (free, no account) emails each request to CATERING_EMAIL. The first request triggers a one-time
# activation email from FormSubmit to that inbox; the owner must click 'Activate Form' once.
CATERING_ENDPOINT = 'https://formsubmit.co/ajax/' + CATERING_EMAIL

# A section with "hidden": true in menu.json is left off the site (e.g. rice combos, not sold yet as of 2026-12-19).
# To show it again, delete that line in menu.json and rebuild.
menu = [s for s in json.loads((SRC / 'menu.json').read_text()) if not s.get('hidden')]
SEC = {s['id']: s for s in menu}

# Short descriptions for items that had none. Kept generic on purpose: no ingredient claims.
DESC = {
    'Veg Thukpa': 'Himalayan noodle soup with vegetables.', 'Chicken Thukpa': 'Himalayan noodle soup with chicken.',
    'Veg Wai Wai Soup': 'Nepali Wai Wai noodles in a hot soup.', 'Chicken Wai Wai Soup': 'Nepali Wai Wai noodles in a hot soup, with chicken.',
    'Veg Wai Wai with Momo': 'Wai Wai noodle soup with veg momos.', 'Chicken Wai Wai with Momo': 'Wai Wai noodle soup with chicken momos.',
    'Paneer Chili': 'Paneer tossed in Indo-Chinese chili sauce.', 'Chicken Chili': 'Chicken tossed in Indo-Chinese chili sauce.',
    'Chicken Chili Sausage': 'Chicken sausage tossed in chili sauce.',
}
for s in menu:
    for it in s['items']:
        n = it['name']
        note = it.get('note', '')
        it['spicy'] = 'spicy' in note.lower()
        if note.lower() == 'spicy': it.pop('note')
        if not it.get('note') and n in DESC: it['note'] = DESC[n]
        it['veg'] = bool(it.get('veg') or re.search(r'\b(Veg|Vegetable|Paneer|Gobi)\b', n))
        it['section'] = s['id']

def items(sec, pred=lambda i: True):
    return [i for i in SEC[sec]['items'] if pred(i)]
def find(name):
    return next(i for s in menu for i in s['items'] if i['name'] == name)
def from_price(lst):
    return min(float(i['price'].strip('$')) for i in lst)

# ---------- Images ----------
_dims = {}
def dims(n):
    if n not in _dims: _dims[n] = Image.open(ROOT / f'assets/img/{n}-960.webp').size
    return _dims[n]
def img(n, alt, sizes, lazy=True, cls=''):
    w, h = dims(n)
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"'
    c = f' class="{cls}"' if cls else ''
    return (f'<img{c} src="/assets/img/{n}-480.webp" srcset="/assets/img/{n}-480.webp 480w, /assets/img/{n}-960.webp 960w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{escape(alt, quote=True)}" {load}>')

# ---------- Shared fragments ----------
def ext(url, label, cls='', event=''):
    e = f' data-event="{event}"' if event else ''
    c = f' class="{cls}"' if cls else ''
    return f'<a{c} href="{escape(url, quote=True)}" target="_blank" rel="noopener"{e}>{label}</a>'
def order_btn(label='Order Online', cls='button'):
    return f'<button class="{cls}" type="button" data-order aria-haspopup="dialog">{label}</button>'
def directions(label='Get Directions', cls='button button-ghost'):
    return ext(DIRECTIONS, label, cls, 'get_directions')
def call(label=None, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<a{c} href="{PHONE}" data-event="phone_call">{label or PHONE_TXT}</a>'
def mail(label=None, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<a{c} href="mailto:{CATERING_EMAIL}?subject=Catering%20request" data-event="catering_email">{label or CATERING_EMAIL}</a>'
def menu_link(label='View Menu', cls='button button-ghost', href='/menu/'):
    return f'<a class="{cls}" href="{href}" data-event="menu_view">{label}</a>'

NAV = [('/menu/', 'Menu', ''), ('/catering/', 'Catering', ''), ('/location/', 'Location', 'nav-hide')]
def header(path):
    links = ''.join(f'<a class="{c}" href="{p}"' + (' aria-current="page"' if p == path else '') + f'>{t}</a>' for p, t, c in NAV)
    return (f'<a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="shell header-inner">'
            f'<a class="wordmark" href="/"><span class="wordmark-name">{NAME}</span><span class="wordmark-sub">Sunnyvale food truck</span></a>'
            f'<nav class="nav" aria-label="Main">{links}{order_btn("Order Online", "button button-small")}</nav></div></header>')

FOOD_LINKS = [('/momos/', 'Momos'), ('/nepali-food/', 'Nepali food'), ('/chow-mein/', 'Chow mein'), ('/fried-rice/', 'Fried rice'),
              ('/indo-chinese-food/', 'Indo-Chinese food'), ('/street-food/', 'Street food')]
def footer():
    food = ''.join(f'<li><a href="{p}">{t}</a></li>' for p, t in FOOD_LINKS)
    return f'''<footer class="footer"><div class="shell"><div class="footer-inner">
<div><a class="wordmark" href="/"><span class="wordmark-name">{NAME}</span><span class="wordmark-sub">Sunnyvale food truck</span></a>
<p style="margin:16px 0 0">{STREET}<br>{CITY}, {REGION} {ZIP}<br>{call()}<br>{mail()}</p></div>
<div><h2>Hours</h2><ul><li>Tuesday–Sunday</li><li>10:30 AM–10 PM</li><li>Closed Monday</li><li>{directions("Get directions", "")}</li></ul></div>
<div><h2>Food</h2><ul>{food}</ul></div>
<div><h2>More</h2><ul><li><a href="/menu/">Full menu</a></li><li><a href="/catering/">Catering</a></li><li><a href="/location/">Hours &amp; location</a></li><li>{ext(DOORDASH, "DoorDash", "", "doordash_click")}</li><li>{ext(UBER, "Uber Eats", "", "ubereats_click")}</li><li>{ext(INSTAGRAM, "Instagram")}</li><li>{ext(FACEBOOK, "Facebook")}</li></ul></div>
</div><div class="footer-base"><span>© {date.today().year} {NAME} · Family owned</span><span>Momos, Nepali food, Indo-Chinese &amp; street food in Sunnyvale, CA</span></div></div></footer>
<nav class="mobile-bar" aria-label="Quick actions">{order_btn("Order Online", "primary")}<a href="/menu/" data-event="menu_view">Menu</a>{call("Call")}{directions("Directions", "")}</nav>
<dialog class="modal" id="order-dialog" aria-labelledby="order-title"><button class="modal-close" type="button" data-close aria-label="Close">×</button>
<p class="eyebrow">Pickup or delivery</p><h2 id="order-title">Order online</h2><p>Choose an app to see today's prices and place your order.</p>
{ext(DOORDASH, 'DoorDash <span aria-hidden="true">→</span>', 'provider doordash', 'doordash_click')}
{ext(UBER, 'Uber Eats <span aria-hidden="true">→</span>', 'provider uber', 'ubereats_click')}
<a class="provider phone" href="{PHONE}" data-event="phone_call">Call the truck · {PHONE_TXT} <span aria-hidden="true">→</span></a>
<p class="modal-note">Prices, delivery area and hours are set by each app. Links open in a new tab.</p></dialog>
<script src="/site.js?v=4" defer></script>'''

def faq_html(faqs):
    return '<div class="faq-list">' + ''.join(f'<details class="faq-item"><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs) + '</div>'
def faq_schema(faqs):
    strip = lambda s: re.sub('<[^>]+>', '', s)
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in faqs]}

def tags(i):
    t = ('<span class="tag">Vegetarian</span>' if i['veg'] else '') + ('<span class="tag hot">Spicy</span>' if i['spicy'] else '')
    return f'<div class="tags">{t}</div>' if t else ''
def dish_card(i, href, label=None):
    ph = f'<div class="dish-photo">{img(i["photo"], i["name"], "(max-width:720px) 50vw, (max-width:1000px) 50vw, 380px")}</div>' if i.get('photo') else ''
    note = f'<p>{escape(i["note"])}</p>' if i.get('note') else ''
    return f'<a class="dish" href="{href}">{ph}<div class="dish-body"><div class="dish-top"><h3>{escape(label or i["name"])}</h3><span class="price">{i["price"]}</span></div>{note}{tags(i)}</div></a>'
def menu_item(i, level='h3'):
    ph = f'<div class="mi-photo">{img(i["photo"], i["name"], "96px")}</div>' if i.get('photo') else ''
    note = f'<p>{escape(i["note"])}</p>' if i.get('note') else ''
    return (f'<article class="mi" data-veg="{int(i["veg"])}">{ph}<div class="mi-body"><div class="mi-top"><{level}>{escape(i["name"])}</{level}>'
            f'<span class="price">{i["price"]}</span></div>{note}{tags(i)}</div></article>')

# ---------- Structured data ----------
def restaurant():
    return {'@type': 'Restaurant', '@id': BASE + '/#restaurant', 'name': NAME, 'url': BASE + '/',
            'description': 'Family-owned food truck in Sunnyvale, CA serving Nepali momos, chow mein, fried rice, Indo-Chinese dishes and street food.',
            'image': [f'{BASE}/assets/food/{n}.jpg' for n in ('chili-momo', 'chicken-chow-mein', 'chicken-chilli', 'chicken-fried-rice', 'chicken-momo')] + [BASE + '/assets/truck.jpg'],
            'logo': {'@type': 'ImageObject', 'url': BASE + '/assets/logo-512.png', 'width': 512, 'height': 512},
            'telephone': '+1-408-900-8359', 'email': CATERING_EMAIL, 'priceRange': '$',
            'servesCuisine': ['Nepalese', 'Indian', 'Indo-Chinese', 'Himalayan', 'Street Food'],
            'address': {'@type': 'PostalAddress', 'streetAddress': STREET, 'addressLocality': CITY, 'addressRegion': REGION, 'postalCode': ZIP, 'addressCountry': 'US'},
            'geo': {'@type': 'GeoCoordinates', 'latitude': GEO[0], 'longitude': GEO[1]}, 'hasMap': GMAPS,
            'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': OPEN_DAYS, 'opens': '10:30', 'closes': '22:00'}],
            'areaServed': [{'@type': 'City', 'name': c} for c in ('Sunnyvale', 'Cupertino', 'Santa Clara', 'Mountain View', 'San Jose')],
            'acceptsReservations': False, 'hasMenu': BASE + '/menu/',
            'sameAs': [GMAPS, YELP, INSTAGRAM, FACEBOOK],
            'potentialAction': [{'@type': 'OrderAction', 'name': 'Order on DoorDash', 'target': {'@type': 'EntryPoint', 'urlTemplate': DOORDASH}},
                                {'@type': 'OrderAction', 'name': 'Order on Uber Eats', 'target': {'@type': 'EntryPoint', 'urlTemplate': UBER}}]}
WEBSITE = {'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'inLanguage': 'en-US', 'publisher': {'@id': BASE + '/#restaurant'}}
def menu_schema():
    def mi(i):
        d = {'@type': 'MenuItem', 'name': i['name'], 'offers': {'@type': 'Offer', 'price': i['price'].strip('$'), 'priceCurrency': 'USD'}}
        if i.get('note'): d['description'] = i['note']
        if i['veg']: d['suitableForDiet'] = 'https://schema.org/VegetarianDiet'
        if i.get('photo'): d['image'] = f'{BASE}/assets/food/{i["photo"]}.jpg'
        return d
    return {'@type': 'Menu', '@id': BASE + '/menu/#menu', 'name': f'{NAME} menu', 'url': BASE + '/menu/', 'inLanguage': 'en',
            'hasMenuSection': [{'@type': 'MenuSection', 'name': s['title'], 'url': f'{BASE}/menu/#{s["id"]}', 'hasMenuItem': [mi(i) for i in s['items']]} for s in menu]}

# ---------- Head / page writer ----------
CSS = re.sub(r'/\*.*?\*/', '', (SRC / 'styles.css').read_text(), flags=re.S)
CSS = re.sub(r'\s*\n\s*', '', CSS)
def verification():
    v = ''
    if GSC_TOKEN: v += f'<meta name="google-site-verification" content="{escape(GSC_TOKEN, quote=True)}">'
    if BING_TOKEN: v += f'<meta name="msvalidate.01" content="{escape(BING_TOKEN, quote=True)}">'
    if GA4_ID: v += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script><script>window.dataLayer=window.dataLayer||[];'
                     f"function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA4_ID}');</script>")
    return v

pages = []
def page(path, title, desc, body, crumb=None, og='chili-momo', extra=(), preload=''):
    url = BASE + path
    graph = [restaurant(), WEBSITE, {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
             'isPartOf': {'@id': BASE + '/#website'}, 'about': {'@id': BASE + '/#restaurant'}, 'inLanguage': 'en-US',
             'primaryImageOfPage': f'{BASE}/assets/food/{og}.jpg'}]
    if crumb:
        graph.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': url}]})
        graph[2]['breadcrumb'] = {'@id': url + '#breadcrumb'}
    graph += list(extra)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    e = lambda s: escape(s, quote=True)
    ogimg = f'{BASE}/assets/food/{og}.jpg'
    head = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(title)}</title><meta name="description" content="{e(desc)}"><meta name="robots" content="index, follow, max-image-preview:large">'
            f'<link rel="canonical" href="{url}"><meta name="theme-color" content="#15294f">'
            f'<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
            f'<meta property="og:type" content="website"><meta property="og:locale" content="en_US"><meta property="og:site_name" content="{NAME}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{ogimg}"><meta property="og:image:alt" content="{e(find_photo_alt(og))}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{ogimg}">'
            f'<link rel="preload" href="/assets/fonts/oswald.woff2" as="font" type="font/woff2" crossorigin>'
            f'<link rel="preload" href="/assets/fonts/dmsans.woff2" as="font" type="font/woff2" crossorigin>{preload}'
            f'<style>{CSS}</style>{verification()}<script type="application/ld+json">{ld}</script></head><body>')
    out = ROOT / path.strip('/') / 'index.html' if path != '/' else ROOT / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + header(path) + f'<main id="main">{body}</main>' + footer() + '</body></html>')
    pages.append(path)

PHOTO_ALT = {'chili-momo': 'Chili momos from Asian Momo House in Sunnyvale', 'chicken-chow-mein': 'Chicken chow mein from Asian Momo House',
             'chicken-chilli': 'Chicken chili, an Indo-Chinese dish', 'chicken-fried-rice': 'Chicken fried rice', 'chicken-momo': 'Steamed chicken momos with chutney',
             'truck': 'The Asian Momo House food truck at night in Sunnyvale', 'gobi-manchurian': 'Gobi Manchurian', 'veg-chow-mein': 'Vegetable chow mein',
             'paneer-chili': 'Paneer chili', 'chicken-jhol-momo': 'Jhol momo in broth', 'veg-fried-rice': 'Vegetable fried rice', 'schezwan-veg-chowmein': 'Schezwan veg chow mein'}
def find_photo_alt(n): return PHOTO_ALT.get(n, NAME)

def intro(crumb, h1, lede, actions=None):
    return (f'<section class="page-intro"><div class="shell"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>'
            f'<h1>{h1}</h1><p class="lede">{lede}</p><div class="actions">{actions if actions is not None else order_btn() + menu_link() + directions()}</div></div></section>')
def visit_strip():
    return (f'<section class="section alt"><div class="shell visit-grid"><div><p class="eyebrow">Visit the truck</p><h2>{NAME}</h2>'
            f'<dl class="info-list"><div class="info-row"><dt>Address</dt><dd>{STREET}<br>{CITY}, {REGION} {ZIP}</dd></div>'
            f'<div class="info-row"><dt>Hours</dt><dd>Tuesday–Sunday · 10:30 AM–10 PM<small>Closed Monday</small></dd></div>'
            f'<div class="info-row"><dt>Phone</dt><dd>{call()}</dd></div></dl><div class="actions on-light">{order_btn()}{directions("Get Directions", "button button-ghost dark")}</div></div>'
            f'<div class="truck">{img("truck", PHOTO_ALT["truck"], "(max-width:1000px) 100vw, 560px")}</div></div></section>')
def related(current):
    links = [(p, t) for p, t in FOOD_LINKS + [('/catering/', 'Catering'), ('/menu/', 'Full menu')] if p != current]
    return f'<section class="section"><div class="shell"><h2 style="font-size:30px;margin-bottom:18px">More from our menu</h2><nav class="related" aria-label="Related pages">' + \
           ''.join(f'<a href="{p}" data-event="category_select">{t}</a>' for p, t in links) + '</nav></div></section>'
def item_section(h2, lst, intro_txt='', sid='', alt=False):
    i = f'<p class="intro">{intro_txt}</p>' if intro_txt else ''
    idattr = f' id="{sid}"' if sid else ''
    return (f'<section class="menu-section{" section alt" if alt else ""}"{idattr}><div class="shell"><h2>{h2}</h2>{i}'
            f'<div class="menu-list">' + ''.join(menu_item(x) for x in lst) + '</div></div></section>')

# =================== HOME ===================
momos, noodles, rice, indo, chaat, rolls, thukpa, trays = (items(k) for k in ('momos', 'noodles', 'rice', 'indo-chinese', 'chaat', 'rolls', 'thukpa', 'trays'))
vegcount = sum(i['veg'] for s in menu for i in s['items'] if s['id'] != 'trays')
CATS = [('/momos/', 'Momos', f'{len(momos)} styles · from ${from_price(momos):.2f}', 'chicken-kothey-momo'),
        ('/chow-mein/', 'Chow Mein', f'{len(noodles)} kinds · from ${from_price(noodles):.2f}', 'chicken-chow-mein'),
        ('/indo-chinese-food/', 'Indo-Chinese', 'Chili chicken, paneer chili, Manchurian', 'chicken-chilli'),
        ('/fried-rice/', 'Fried Rice', f'{len(rice) - 1} kinds · from ${from_price([i for i in rice if i["name"] != "Steamed Rice"]):.2f}', 'chicken-fried-rice'),
        ('/nepali-food/', 'Thukpa &amp; Wai Wai', 'Himalayan noodle soups', None),
        ('/street-food/', 'Street Food', 'Chili momo, sausage, samosa', 'chicken-sausage'),
        ('/menu/?veg=1', 'Vegetarian', f'{vegcount} vegetarian dishes', 'gobi-manchurian'),
        ('/catering/', 'Party Trays', f'Half &amp; full trays · from ${from_price(trays):.0f}', 'veg-momo')]
def cat_tiles():
    out, plain = '', 0
    for href, name, meta, ph in CATS:
        body = f'<span class="cat-body"><span class="cat-name">{name}</span><span class="cat-meta">{meta}</span></span>'
        if ph: out += f'<a class="cat" href="{href}" data-event="category_select">{img(ph, "", "(max-width:1000px) 50vw, 290px")}{body}</a>'
        else: out += f'<a class="cat plain" href="{href}" data-event="category_select">{body}</a>'
    return '<div class="cat-grid">' + out + '</div>'
FAVS = [('Steamed Chicken Momo', '/momos/', 'Steamed Momo'), ('Chili Chicken Momo', '/momos/', 'Chili Momo'), ('Chicken Chow Mein', '/chow-mein/', None),
        ('Chicken Chili', '/indo-chinese-food/', None), ('Chicken Fried Rice', '/fried-rice/', None), ('Gobi Manchurian', '/indo-chinese-food/', None)]
REVIEWS = [('Srija S.', 'Bhuwan gave us great service. We ordered chicken chili, chowmein, and momo, and it was all really good. My favorite place to go for Nepali food.'),
           ('Kevin Kauffman', 'Pretty solid chili momo. Great heat. Would come again.'),
           ('Mary Ann Manago', 'The Indian fried rice is good, serving and service are excellent.'),
           ('Rahul Solanki', 'Chilli momos were really good, and must try! Overall the service was good too!')]
HOME_FAQ = [
    ('Where can I get momos in Sunnyvale?', f'At the Asian Momo House food truck, {STREET}, Sunnyvale, CA {ZIP}. We serve steamed, chili, kothey, fried and jhol momos in chicken or veg.'),
    ('What are your hours?', 'Tuesday to Sunday, 10:30 AM to 10 PM. Closed Monday.'),
    ('What kind of food do you serve?', 'Nepali food (momos, thukpa, Wai Wai soups), Indo-Chinese dishes (chow mein, fried rice, chicken chili, paneer chili, Gobi Manchurian) and street food (chili momo, chicken sausage, samosa chaat, rolls). See the <a href="/menu/">full menu</a>.'),
    ('What vegetarian options do you have?', 'Every momo style comes in veg. We also make veg, schezwan and paneer chow mein, veg and paneer fried rice, paneer chili, Gobi Manchurian, veg thukpa, and veg and paneer rolls.'),
    ('Can I order online?', f'Yes. Order for pickup or delivery on DoorDash or Uber Eats, or call {call()}.'),
    ('Do you provide catering?', f'Yes. We make half and full party trays of momos, chow mein, fried rice and Indo-Chinese dishes. A full momo tray is 110 pieces. <a href="/catering/">Request catering</a>, call {call()} or email {mail()}.')]
home = f'''<section class="hero"><div class="shell hero-inner"><div>
<p class="status" data-status><span class="status-dot" aria-hidden="true"></span><span data-status-text>{HOURS_TXT}</span></p>
<h1>Asian <span>Momo House</span></h1>
<p class="cuisines"><span>Momos</span> <i>•</i> <span>Nepali Food</span> <i>•</i> <span>Indo-Chinese</span> <i>•</i> <span>Chow Mein</span> <i>•</i> <span>Street Food</span></p>
<div class="actions">{order_btn("Order online")}{menu_link("See the menu")}{directions("Directions")}</div>
<ul class="hero-facts"><li>{ext(DIRECTIONS, f"<strong>{STREET}</strong>, {CITY}", "", "get_directions")}</li><li>{call(f"<strong>{PHONE_TXT}</strong>")}</li></ul></div>
<div class="hero-media"><div class="photo-main">{img("chili-momo", PHOTO_ALT["chili-momo"], "(max-width:1000px) 90vw, 560px", lazy=False)}</div>
<div class="photo-inset">{img("chicken-momo", PHOTO_ALT["chicken-momo"], "(max-width:1000px) 45vw, 260px")}</div>
<div class="hero-badge" aria-hidden="true"><div><b>9 pcs</b><span>per plate</span></div></div></div></div></section>
<section class="section"><div class="shell"><div class="section-head"><div><h2>What we serve</h2></div>{menu_link("Full menu →", "text-link")}</div>{cat_tiles()}</div></section>
<section class="section alt"><div class="shell"><div class="section-head"><div><h2>Customer favorites</h2></div>{order_btn("Order Online", "button button-small")}</div>
<div class="dish-grid">{"".join(dish_card(find(n), h, l) for n, h, l in FAVS)}</div></div></section>
<section class="band" aria-labelledby="momo-title"><div class="shell band-inner"><div>
<p class="eyebrow">New to momos?</p><h2 id="momo-title">Nepal's favorite dumpling</h2>
<p>Momos are dumplings from Nepal and the Himalayas, filled with seasoned chicken or vegetables and served with chutney for dipping.</p>
<p>Every style comes in chicken or veg. Not sure where to start? Get the steamed momo first, then try the chili momo next time.</p>
<a class="text-link" href="/momos/">All momo styles &amp; prices →</a></div>
<ul class="styles"><li><strong>Steamed</strong><span>Soft, juicy, and classic.</span></li><li><strong>Chili</strong><span>Tossed in a spicy, saucy chili glaze.</span></li><li><strong>Kothey</strong><span>Pan-fried with a crisp golden bottom.</span></li><li><strong>Jhol</strong><span>Served in a warm, tangy broth.</span></li></ul></div></section>
<section class="section" id="catering"><div class="shell"><div class="catering-band"><div class="copy"><p class="eyebrow">Catering</p><h2>Party trays &amp; catering</h2>
<p>Office lunches, birthdays and family events. Half and full trays of momos, chow mein, fried rice and Indo-Chinese dishes.</p>
<ul class="tray-list"><li><span>Momo full tray · 110 pieces</span><span>from $120</span></li><li><span>Chow mein &amp; fried rice full trays</span><span>from $130</span></li><li><span>Half trays</span><span>from $70</span></li></ul>
<div class="actions"><a class="button" href="/catering/#quote" data-event="catering_click">Request Catering</a>{call("Call " + PHONE_TXT, "button button-ghost")}</div><p style="margin:16px 0 0;font-size:15px;color:rgba(255,255,255,.8)">Or email {mail()}</p></div>
<div class="photo">{img("chicken-fried-rice", "Chicken fried rice for a party tray", "(max-width:1000px) 100vw, 560px")}</div></div></div></section>
<section class="section alt" id="reviews"><div class="shell"><div class="section-head"><div><h2>Google reviews</h2></div>{ext(GMAPS, "Read all reviews on Google →", "text-link")}</div>
<div class="reviews-grid">{"".join(f'<figure class="review"><div class="stars" role="img" aria-label="5 out of 5 stars">★★★★★</div><blockquote>“{escape(q)}”</blockquote><figcaption>{n} <span>· Google review</span></figcaption></figure>' for n, q in REVIEWS)}</div></div></section>
<section class="section" id="visit"><div class="shell visit-grid"><div><h2>Hours &amp; location</h2>
<dl class="info-list"><div class="info-row"><dt>Address</dt><dd>{STREET}<br>{CITY}, {REGION} {ZIP}<small>Food truck</small></dd></div>
<div class="info-row"><dt>Hours</dt><dd><table class="hours" data-hours><tbody>{"".join(f'<tr data-day="{d[:3]}"><td>{d}</td><td>{"10:30 AM–10 PM" if d in OPEN_DAYS else "Closed"}</td></tr>' for d in DAYS)}</tbody></table></dd></div>
<div class="info-row"><dt>Phone</dt><dd>{call()}<small>Questions about ingredients or allergies? Just ask.</small></dd></div></dl>
<div class="actions on-light">{directions("Get Directions", "button")}{order_btn("Order Online", "button button-ghost dark")}</div></div>
<div class="map"><iframe title="Map to Asian Momo House, 153 E Fremont Ave, Sunnyvale" src="https://www.google.com/maps?q=Asian+Momo+House,+153+E+Fremont+Ave,+Sunnyvale,+CA+94087&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div></div></section>
<section class="section alt" id="faq"><div class="shell faq-inner"><div><h2>Questions</h2></div>{faq_html(HOME_FAQ)}</div></section>'''
page('/', 'Asian Momo House | Momos, Nepali & Indo-Chinese Food in Sunnyvale',
     'Momos, chow mein, Nepali food, Indo-Chinese dishes and street food from a Sunnyvale food truck. Order on DoorDash or Uber Eats, or request catering.',
     home, extra=[faq_schema(HOME_FAQ)],
     preload='<link rel="preload" as="image" href="/assets/img/chili-momo-480.webp" imagesrcset="/assets/img/chili-momo-480.webp 480w, /assets/img/chili-momo-960.webp 960w" imagesizes="(max-width:1000px) 90vw, 560px" fetchpriority="high">')

# =================== MENU ===================
tabs = ''.join(f'<a href="#{s["id"]}" data-event="category_select">{escape(s["title"])}</a>' for s in menu)
msecs = ''.join(f'<section class="menu-section" id="{s["id"]}" data-section><div class="shell"><h2>{escape(s["title"])}</h2>'
                + (f'<p class="intro">{escape(s["intro"])}</p>' if s['intro'] else '')
                + '<div class="menu-list">' + ''.join(menu_item(i) for i in s['items']) + '</div></div></section>' for s in menu)
menu_body = (intro('Menu', 'Menu', f'Momos, thukpa, chow mein, fried rice, Indo-Chinese specials, street food, rolls, party trays and drinks. Prices are our truck prices; delivery apps may charge more.',
                   order_btn() + call('Call ' + PHONE_TXT, 'button button-ghost') + directions())
             + f'<div class="menu-tools"><div class="shell"><nav class="menu-tabs" aria-label="Menu sections">{tabs}</nav>'
             + '<label class="sr-only" for="menu-search">Search the menu</label><input class="menu-search" id="menu-search" type="search" placeholder="Search the menu (e.g. paneer)" autocomplete="off">'
             + '</div></div>' + msecs + '<div class="shell"><p class="no-results" data-no-results hidden>No dishes match your search.</p>'
             + f'<div class="menu-note"><p>Menu last checked September 17, 2026. Prices and availability can change; your delivery app shows the final price before you order. For allergy or ingredient questions, call {call()}.</p>{order_btn()}</div></div>')
page('/menu/', 'Menu & Prices | Asian Momo House, Sunnyvale',
     'Full Asian Momo House menu with prices: momos, thukpa, Wai Wai, chow mein, fried rice, chili chicken, Gobi Manchurian, chicken sausage, rolls and party trays.',
     menu_body, crumb='Menu', extra=[menu_schema()])

# =================== FOOD PAGES ===================
def food_page(path, crumb, title, desc, h1, lede, sections, prose, faqs, og):
    body = intro(crumb, h1, lede)
    body += ''.join(item_section(h, lst, t, alt=(k % 2 == 1)) for k, (h, t, lst) in enumerate(sections))
    if prose: body += f'<section class="section"><div class="shell prose">{prose}</div></section>'
    body += f'<section class="section alt"><div class="shell faq-inner"><div><h2>{crumb} FAQ</h2></div>{faq_html(faqs)}</div></section>'
    body += visit_strip().replace('section alt', 'section') + related(path)
    page(path, title, desc, body, crumb=crumb, og=og, extra=[faq_schema(faqs)])

momo_tr = [i for i in trays if 'Momo' in i['name']]
food_page('/momos/', 'Momos', 'Momos in Sunnyvale | Steamed, Chili & Kothey | Asian Momo House',
    'Nepali momos in Sunnyvale: steamed, chili, kothey, fried and jhol momo in chicken or veg, from $13.99 for 9 pieces. Momo party trays of 110 pieces.',
    'Momos <span style="color:var(--marigold)">in Sunnyvale</span>',
    'Nepali dumplings from our food truck at 153 E Fremont Ave: steamed, chili, kothey, fried and jhol, in chicken or veg. Nine pieces per plate with house chutney.',
    [('Momo plates', 'Nine pieces per plate, served with house chutney.', momos),
     ('Momo party trays', '110 pieces per full tray.', momo_tr)],
    '<h2>Momo styles</h2><p><strong>Steamed:</strong> soft, juicy and classic. <strong>Chili:</strong> tossed in a spicy chili sauce. <strong>Kothey:</strong> pan-fried with a crisp golden bottom. <strong>Fried:</strong> deep-fried. <strong>Jhol:</strong> served in a warm, tangy broth.</p><p>New to momos? Start with the steamed momo, then try the chili momo next time.</p>',
    [('What are momos?', 'Momos are Nepali dumplings from the Himalayas, filled with seasoned chicken or vegetables and served with chutney.'),
     ('Do you have vegetarian momos?', 'Yes. Every momo style comes in veg.'),
     ('How many momos are in a plate?', 'Nine pieces. Steamed momo is $13.99; chili, kothey and jhol momo are $14.99–$15.99.'),
     ('Can I order momos for a party?', 'Yes. A full momo tray is 110 pieces: veg $120, chicken $130, chicken chili momo $150. See <a href="/catering/">catering</a>.')], 'chili-momo')

food_page('/nepali-food/', 'Nepali Food', 'Nepali Food in Sunnyvale: Momos & Thukpa | Asian Momo House',
    'Family-owned Nepali food truck in Sunnyvale: momos, jhol momo, thukpa and Wai Wai noodle soup. 153 E Fremont Ave, open Tue–Sun.',
    'Nepali Food <span style="color:var(--marigold)">in Sunnyvale</span>',
    'Momos, jhol momo, thukpa and Wai Wai noodle soups from a family-owned Nepali food truck at 153 E Fremont Ave.',
    [('Thukpa &amp; Wai Wai', 'Warm Himalayan noodle soups.', thukpa),
     ('Jhol momo &amp; kothey', 'See every style on the <a href="/momos/">momos page</a>.', [i for i in momos if 'Jhol' in i['name'] or 'Kothey' in i['name']])], '',
    [('Do you serve Nepali food?', 'Yes. Momos, jhol momo, thukpa and Wai Wai soups are Nepali and Himalayan dishes on our everyday menu.'),
     ('What is thukpa?', 'A Himalayan noodle soup. We make veg thukpa ($14.99) and chicken thukpa ($15.99).'),
     ('What is Wai Wai soup?', 'A hot soup made with Nepali Wai Wai noodles, in veg or chicken, or with momos added.'),
     ('Where are you?', f'Our truck is at {STREET}, {CITY}, CA {ZIP}, open Tuesday to Sunday, 10:30 AM to 10 PM.')], 'chicken-jhol-momo')

cm_tr = [i for i in trays if 'Chow Mein' in i['name']]
food_page('/chow-mein/', 'Chow Mein', 'Chow Mein in Sunnyvale | Asian Momo House Food Truck',
    'Wok-tossed chow mein in Sunnyvale: vegetable, schezwan veg, paneer, chicken and egg chow mein from $14.99. Party trays available. Order online.',
    'Chow Mein <span style="color:var(--marigold)">in Sunnyvale</span>',
    'Wok-tossed noodles with vegetables, schezwan sauce, paneer, chicken or egg. From $14.99.',
    [('Chow mein', 'Wok-tossed noodles.', noodles), ('Chow mein party trays', '', cm_tr)], '',
    [('What kinds of chow mein do you have?', 'Vegetable, schezwan veg, paneer, chicken and egg chow mein.'),
     ('Is there vegetarian chow mein?', 'Yes: vegetable ($14.99), schezwan veg ($14.99, spicy) and paneer ($14.99).'),
     ('Can I order chow mein for a group?', 'Yes. Veg chow mein trays are $70 (half) and $130 (full); a full chicken chow mein tray is $140.')], 'chicken-chow-mein')

fr_tr = [i for i in trays if 'Fried Rice' in i['name']]
food_page('/fried-rice/', 'Fried Rice', 'Fried Rice in Sunnyvale | Asian Momo House Food Truck',
    'Chicken, egg, vegetable, schezwan and paneer fried rice in Sunnyvale from $14.99, plus steamed rice and fried rice party trays. Order online.',
    'Fried Rice <span style="color:var(--marigold)">in Sunnyvale</span>',
    'Vegetable, chicken, egg, schezwan and paneer fried rice. From $14.99.',
    [('Fried rice', '', rice), ('Fried rice party trays', '', fr_tr)], '',
    [('What fried rice do you have?', 'Vegetable, chicken, egg, schezwan veg and paneer veg fried rice, plus steamed rice.'),
     ('Is there vegetarian fried rice?', 'Yes: vegetable, schezwan veg and paneer veg fried rice, $14.99 each.'),
     ('Can I get fried rice for a party?', 'Yes. Veg fried rice trays are $70 (half) and $130 (full); a full chicken fried rice tray is $135.')], 'chicken-fried-rice')

ic_tr = [i for i in trays if any(k in i['name'] for k in ('Chili', 'Manchurian'))]
schezwan = [i for s in ('noodles', 'rice') for i in items(s) if 'Schezwan' in i['name']]
food_page('/indo-chinese-food/', 'Indo-Chinese Food', 'Indo-Chinese Food in Sunnyvale | Asian Momo House',
    'Indo-Chinese food in Sunnyvale: chicken chili, paneer chili, Gobi Manchurian, schezwan noodles and rice, and chili momo. Order online.',
    'Indo-Chinese Food <span style="color:var(--marigold)">in Sunnyvale</span>',
    'Indian-Chinese favorites: chicken chili, paneer chili, Gobi Manchurian, schezwan chow mein and fried rice, and chili momo.',
    [('Indo-Chinese specials', '', indo), ('Schezwan &amp; chili momo', '', schezwan + [i for i in momos if 'Chili' in i['name']]),
     ('Indo-Chinese party trays', '', ic_tr)], '',
    [('What is Indo-Chinese food?', 'Chinese-style dishes adapted to Indian tastes, such as chili chicken, paneer chili and Manchurian.'),
     ('What Indo-Chinese dishes do you serve?', 'Chicken chili, paneer chili, Gobi Manchurian, chicken chili sausage, schezwan chow mein, schezwan fried rice and chili momo.'),
     ('Which Indo-Chinese dishes are vegetarian?', 'Paneer chili, Gobi Manchurian, schezwan veg chow mein, schezwan veg fried rice and veg chili momo.')], 'chicken-chilli')

SF = [find(n) for n in ('Chili Chicken Momo', 'Chili Momo (Veg)', 'Chicken Sausage', 'Chicken Chili Sausage', 'Samosa Chaat', 'Chicken Chow Mein', 'Schezwan Veg Chow Mein')]
food_page('/street-food/', 'Street Food', 'Street Food in Sunnyvale: Chili Momo & Sausage | Asian Momo House',
    'Street food from a Sunnyvale food truck: chili momo, chicken sausage, chicken chili sausage, samosa chaat, chow mein and rolls. Order online.',
    'Street Food <span style="color:var(--marigold)">in Sunnyvale</span>',
    'Chili momo, chicken sausage, samosa chaat, chow mein and rolls, hot from our food truck at 153 E Fremont Ave.',
    [('Street food favorites', '', SF), ('Special rolls', '', rolls)], '',
    [('What street food do you serve?', 'Chili momo, chicken sausage, chicken chili sausage, samosa chaat, chow mein and rolls (paneer, veg, chicken and egg).'),
     ('What is chili momo?', 'Momos tossed in a spicy chili sauce, in chicken or veg. $15.99 for 9 pieces.'),
     ('Can I order online?', 'Yes, on DoorDash or Uber Eats, or call the truck.')], 'chicken-sausage')

# =================== CATERING ===================
CAT_FAQ = [('What do your party trays include?', 'Half and full trays of momos, chow mein, fried rice, chicken chili, paneer chili and Gobi Manchurian. A full momo tray is 110 pieces.'),
           ('How much is catering?', 'Full trays are $120–$150 and half trays are $70. See the tray prices above.'),
           ('How do I book catering?', f'Send the form below, call {call()} or email {mail()}. We’ll confirm the menu, quantities and details with you.'),
           ('Which areas do you cater?', 'Our truck is in Sunnyvale, near Cupertino, Santa Clara, Mountain View and San Jose. Tell us your event location and we’ll let you know what we can do.')]
form = f'''<form class="form-card" id="quote" data-catering-form data-endpoint="{escape(CATERING_ENDPOINT, quote=True)}" method="post" action="{escape(CATERING_ENDPOINT or '#quote', quote=True)}" novalidate>
<h2 style="font-size:32px;margin-bottom:6px">Request catering</h2><p style="color:var(--muted);margin:0 0 22px">Tell us about your event. Fields marked * are required.</p>
<div class="form-grid">
<label class="field">Full name *<input name="name" autocomplete="name" required></label>
<label class="field">Phone *<input name="phone" type="tel" autocomplete="tel" required></label>
<label class="field">Email *<input name="email" type="email" autocomplete="email" required></label>
<label class="field">Event date *<input name="event_date" type="date" required></label>
<label class="field">Event location<input name="event_location" placeholder="City or address"></label>
<label class="field">Number of guests<input name="guests" type="number" min="1" inputmode="numeric"></label>
<label class="field full">Food preferences<input name="preferences" placeholder="e.g. momo tray, veg chow mein, paneer chili"></label>
<label class="field full">Additional information<textarea name="details"></textarea></label>
<label class="hp" aria-hidden="true">Leave this empty<input name="_honey" tabindex="-1" autocomplete="off"></label><input type="hidden" name="_subject" value="New catering request (asianmomohousetruck.com)"><input type="hidden" name="_template" value="table">
</div><div class="actions" style="margin-top:20px"><button class="button" type="submit">Request Catering</button>{call("Or call " + PHONE_TXT, "button button-ghost dark")}</div><p style="margin:14px 0 0;color:var(--muted);font-size:15px">Prefer email? {mail()}</p>
<p class="form-status" data-form-status role="status" aria-live="polite"></p></form>'''
cat_body = (intro('Catering', 'Catering &amp; <span style="color:var(--marigold)">Party Trays</span>',
                  'Momos, chow mein, fried rice and Indo-Chinese trays for office lunches, birthdays and private events. Based in Sunnyvale.',
                  '<a class="button" href="#quote" data-event="catering_click">Request Catering</a>' + call('Call ' + PHONE_TXT, 'button button-ghost'))
            + item_section('Party tray prices', trays, 'Full momo trays are 110 pieces. Call with questions about quantities.', 'trays')
            + f'<section class="section alt"><div class="shell visit-grid"><div class="prose"><h2>How it works</h2><p>Send a request with your date, location and guest count, call {call()} or email {mail()}. We’ll confirm the menu, quantities and details with you.</p><p>Popular for office and corporate lunches, birthdays, family gatherings and community events.</p></div>{form}</div></section>'
            + f'<section class="section"><div class="shell faq-inner"><div><h2>Catering FAQ</h2></div>{faq_html(CAT_FAQ)}</div></section>' + related('/catering/'))
page('/catering/', 'Catering & Party Trays in Sunnyvale | Asian Momo House',
     'Momo, chow mein, fried rice and Indo-Chinese party trays for office lunches, birthdays and events in Sunnyvale and the South Bay. Full trays from $120.',
     cat_body, crumb='Catering', og='chicken-fried-rice', extra=[faq_schema(CAT_FAQ)])

# =================== LOCATION ===================
LOC_FAQ = [('Where is Asian Momo House?', f'{STREET}, {CITY}, {REGION} {ZIP}. We are a food truck, a short drive from Cupertino, Santa Clara and Mountain View.'),
           ('What are your hours?', 'Tuesday to Sunday, 10:30 AM to 10 PM. Closed Monday.'),
           ('Can I order ahead?', f'Yes. Order for pickup or delivery on DoorDash or Uber Eats, or call {call()}.')]
loc_body = (intro('Hours &amp; Location', 'Hours &amp; <span style="color:var(--marigold)">Location</span>', f'Asian Momo House is a food truck at {STREET}, {CITY}, {REGION} {ZIP}.',
                  directions('Get Directions', 'button') + call('Call ' + PHONE_TXT, 'button button-ghost') + order_btn('Order Online', 'button button-ghost'))
            + f'''<section class="section"><div class="shell visit-grid"><div><dl class="info-list"><div class="info-row"><dt>Address</dt><dd>{STREET}<br>{CITY}, {REGION} {ZIP}</dd></div>
<div class="info-row"><dt>Hours</dt><dd><table class="hours" data-hours><tbody>{"".join(f'<tr data-day="{d[:3]}"><td>{d}</td><td>{"10:30 AM–10 PM" if d in OPEN_DAYS else "Closed"}</td></tr>' for d in DAYS)}</tbody></table></dd></div>
<div class="info-row"><dt>Phone</dt><dd>{call()}</dd></div><div class="info-row"><dt>Order</dt><dd>{ext(DOORDASH, "DoorDash", "", "doordash_click")} · {ext(UBER, "Uber Eats", "", "ubereats_click")}</dd></div></dl>
<div class="truck">{img("truck", PHOTO_ALT["truck"], "(max-width:1000px) 100vw, 560px")}</div></div>
<div class="map" style="height:560px"><iframe title="Map to Asian Momo House, 153 E Fremont Ave, Sunnyvale" src="https://www.google.com/maps?q=Asian+Momo+House,+153+E+Fremont+Ave,+Sunnyvale,+CA+94087&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div></div></section>
<section class="section alt"><div class="shell faq-inner"><div><h2>Good to know</h2></div>{faq_html(LOC_FAQ)}</div></section>''' + related('/location/'))
page('/location/', 'Hours & Location | Asian Momo House Food Truck, Sunnyvale',
     'Asian Momo House food truck: 153 E Fremont Ave, Sunnyvale, CA 94087. Open Tuesday–Sunday 10:30 AM–10 PM, closed Monday. Directions and phone.',
     loc_body, crumb='Hours & Location', og='chili-momo', extra=[faq_schema(LOC_FAQ)])

# =================== Crawl files & 404 ===================
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + ''.join(f'  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in pages) + '</urlset>\n')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /Portfolio/\n\nSitemap: {BASE}/sitemap.xml\n')
h404 = (ROOT / 'index.html').read_text().split('<main id="main">')[0]
h404 = re.sub(r'<link rel="canonical"[^>]*>|<link rel="preload" as="image"[^>]*>|<script type="application/ld\+json">.*?</script>|<meta property="og:url"[^>]*>', '', h404)
h404 = h404.replace('index, follow, max-image-preview:large', 'noindex').replace('<title>Asian Momo House | Momos, Nepali &amp; Indo-Chinese Food in Sunnyvale</title>', '<title>Page not found | Asian Momo House</title>')
(ROOT / '404.html').write_text(h404 + '<main id="main">' + intro('Not found', 'Page not found', 'That page isn’t here. Try the menu or order online.') + '</main>' + footer() + '</body></html>')
print(f'Built {len(pages)} pages: {", ".join(pages)}')
