"""Landing Gumroad: via ogni link che porta fuori dalla pagina (Giorgio, 7 dic 2026).
«Il cliente non deve più andare fuori, deve andare solo nel carrello»: niente «Vedi tutti gli ebook di …»
né altri link al profilo/negozio. Restano solo i pulsanti di acquisto (data-gumroad-action="buy")
e il riquadro del bundle. Vale per tutti i brand (un token per account).
Uso: GUMROAD_TOKEN=… [GUMROAD_TOKEN_*=…] python3 landing_togli_link.py [--prova]"""
import json, os, re, sys, urllib.parse, urllib.request

PROVA = '--prova' in sys.argv
API = 'https://api.gumroad.com/v2/'


def chiama(metodo, percorso, token, dati=None):
    corpo = urllib.parse.urlencode(dati).encode() if dati else None
    r = urllib.request.Request(API + percorso, data=corpo, method=metodo, headers={'Authorization': 'Bearer ' + token})
    return json.load(urllib.request.urlopen(r, timeout=90))


A = re.compile(r'<a\b[^>]*>.*?</a>', re.S | re.I)


def esterno(a):
    """Link che porta il cliente a girare fuori dalla pagina: «Vedi tutti gli ebook…», negozio/profilo, sito.
    I pulsanti d'acquisto e il riquadro bundle (link a un prodotto /l/…) restano."""
    if 'data-gumroad-action' in a: return False
    testo = re.sub(r'<[^>]+>', ' ', a).lower()
    h = re.search(r'href\s*=\s*["\']([^"\']*)', a, re.I)
    h = h.group(1).strip() if h else ''
    if re.search(r'vedi tutti|tutti gli ebook|altri ebook|negozio|catalogo|scopri (gli|tutti)', testo): return True
    if re.match(r'^https?://[^/]+/?(\?.*)?$', h): return True          # radice del profilo/sito
    return False


def pulisci(html):
    tolti = []
    def via(m):
        a = m.group(0)
        if esterno(a):
            tolti.append(re.sub(r'<[^>]+>', ' ', a).strip()[:80]); return ''
        return a
    nuovo = A.sub(via, html)
    # contenitori rimasti vuoti (es. <p class="..."></p>, <div ...>   </div>)
    for _ in range(3):
        nuovo = re.sub(r'<(p|div|section|nav)\b[^>]*>\s*</\1>', '', nuovo)
    return nuovo, tolti


fonti = dict(os.environ); fonti.update(json.loads(os.environ.get('SEGRETI') or '{}'))  # tutti gli account Gumroad (un segreto per brand)
tokens = {k: v.strip() for k, v in fonti.items() if 'GUMROAD' in k and 'TOKEN' in k and isinstance(v, str) and v.strip()}
if not tokens: raise SystemExit('nessun GUMROAD_TOKEN')
totale = 0
for nome, tok in sorted(tokens.items()):
    try:
        prodotti, chiave = [], None
        while True:   # l'API restituisce 10 prodotti per pagina
            r = chiama('GET', 'products' + (f'?page_key={chiave}' if chiave else ''), tok)
            prodotti += r['products']; chiave = r.get('next_page_key')
            if not chiave: break
    except Exception as e:
        print(nome, 'ERRORE lettura prodotti', e); continue
    print(f'== {nome}: {len(prodotti)} prodotti')
    for p in prodotti:
        html = p.get('custom_html')
        if html is None:
            try: html = chiama('GET', 'products/' + p['id'], tok)['product'].get('custom_html')
            except Exception as e: print('  ', p['name'][:50], 'ERRORE', e); continue
        if not html:
            print('  ', p['name'][:50], '-> SENZA LANDING'); continue
        nuovo, tolti = pulisci(html)
        if not tolti:
            print('  ', p['name'][:50], '-> ok, nessun link esterno'); continue
        print('  ', p['name'][:50], '-> tolgo', tolti)
        totale += 1
        if not PROVA:
            r = chiama('PUT', 'products/' + p['id'], tok, {'custom_html': nuovo})
            resto = r.get('product', {}).get('custom_html') or ''
            print('      salvato', 'OK' if not pulisci(resto)[1] else 'ATTENZIONE: link ancora presente')
print('pagine sistemate' if not PROVA else 'pagine da sistemare', totale)
