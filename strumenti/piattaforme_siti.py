#!/usr/bin/env python3
"""6 dic 2026: per le pagine di destinazione delle inserzioni di ebook (strategia/annunci_ebook.json) capisce con che piattaforma sono fatte
(Shopify, WordPress/WooCommerce, Systeme.io, ClickFunnels, Kajabi, Gumroad, ...) e il prezzo visibile. Gratis (solo GitHub)."""
import json, re, urllib.request, urllib.parse
d = json.load(open('strategia/annunci_ebook.json'))
FIRME = [('Gumroad', r'gumroad'), ('Shopify', r'cdn\.shopify|shopify\.com|Shopify\.theme'), ('Systeme.io', r'systeme\.io'),
         ('ClickFunnels', r'clickfunnels|cf-page'), ('Kajabi', r'kajabi'), ('Teachable', r'teachable'), ('Thinkific', r'thinkific'),
         ('WooCommerce', r'woocommerce'), ('WordPress', r'wp-content|wp-includes'), ('Elementor', r'elementor'), ('ThriveCart', r'thrivecart'),
         ('Stripe', r'js\.stripe\.com'), ('PayPal', r'paypal\.com/sdk|paypalobjects'), ('Wix', r'wixstatic|wix\.com'), ('Squarespace', r'squarespace'),
         ('HighLevel', r'leadconnectorhq|msgsndr|gohighlevel'), ('Podia', r'podia'), ('Sellfy', r'sellfy'), ('Payhip', r'payhip'), ('Webflow', r'webflow')]
visti, out = set(), []
for sett in ('psicologia', 'fitness', 'lavoro', 'generale'):
    for x in d.get(sett, []):
        u = x.get('link') or ''
        if not u.startswith('http') or any(s in u for s in ('fb.me', 'instagram.com', 'amazon.', 'play.google', 'apps.apple')):
            continue
        k = urllib.parse.urlparse(u).netloc + urllib.parse.urlparse(u).path
        if k in visti:
            continue
        visti.add(k)
        try:
            h = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read(800000).decode('utf-8', 'ignore')
        except Exception as e:
            out.append({'settore': sett, 'pagina': x['pagina'], 'url': u, 'errore': str(e)[:80]}); continue
        pf = [n for n, r in FIRME if re.search(r, h, re.I)]
        tit = re.search(r'<title[^>]*>(.*?)</title>', h, re.S | re.I)
        prezzi = sorted(set(re.findall(r'(\d{1,3}(?:[.,]\d{2})?)\s?(?:€|&euro;|EUR)|€\s?(\d{1,3}(?:[.,]\d{2})?)', h)))[:6]
        out.append({'settore': sett, 'pagina': x['pagina'], 'url': u, 'piattaforma': pf, 'titolo': (tit.group(1).strip()[:120] if tit else ''),
                    'prezzi': [a or b for a, b in prezzi]})
        print(sett, '|', x['pagina'][:30], '|', pf, '|', out[-1]['prezzi'], flush=True)
json.dump(out, open('strategia/annunci_ebook_siti.json', 'w'), ensure_ascii=False, indent=1)
