#!/usr/bin/env python3
"""DA DOVE ARRIVANO LE VENDITE (3 dic 2026, Giorgio): vendite Gumroad raggruppate per fonte (YouTube, Facebook, Instagram, TikTok,
sito, diretto). Fonte = utm_source del link (Facebook/sito la mettono sempre) oppure il sito di provenienza (referrer).
Non stampa nomi, e-mail o dati dei clienti: solo conteggi e incassi per fonte e per ebook."""
import collections, json, os, re, urllib.parse, urllib.request

T = os.environ['GUMROAD_TOKEN'].strip()


def fonte(v):
    ref = str(v.get('referrer') or '').lower()
    q = urllib.parse.parse_qs(urllib.parse.urlparse(ref).query)
    u = (q.get('utm_source') or [''])[0] or str(v.get('utm_source') or '')
    testo = (u + ' ' + ref).lower()
    for chiave, nome in (('youtu', 'YouTube'), ('facebook', 'Facebook'), ('fb.', 'Facebook'), ('instagram', 'Instagram'),
                         ('tiktok', 'TikTok'), ('kaopsicologia.it', 'Sito'), ('sito', 'Sito')):
        if chiave in testo:
            return nome
    return 'Diretto/sconosciuto' if not testo.strip() else ref[:40]


vendite, pagina = [], ''
while True:
    r = json.load(urllib.request.urlopen('https://api.gumroad.com/v2/sales?access_token=' + T + (f'&page_key={pagina}' if pagina else ''), timeout=60))
    vendite += r.get('sales', [])
    pagina = r.get('next_page_key')
    if not pagina:
        break
per_fonte = collections.defaultdict(lambda: [0, 0.0]); per_ebook = collections.defaultdict(lambda: collections.Counter())
for v in vendite:
    f = fonte(v); euro = float(v.get('price', 0)) / 100
    per_fonte[f][0] += 1; per_fonte[f][1] += euro
    per_ebook[v.get('product_name', '?')][f] += 1
print(f'VENDITE TOTALI: {len(vendite)}')
for f, (n, e) in sorted(per_fonte.items(), key=lambda z: -z[1][0]):
    print(f'  {f:22s} {n:4d} vendite  {e:8.2f}')
print('PER EBOOK:')
for p, c in per_ebook.items():
    print(f'  {p}: ' + ', '.join(f'{k} {n}' for k, n in c.most_common()))
