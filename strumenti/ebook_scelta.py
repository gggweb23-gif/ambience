#!/usr/bin/env python3
"""EBOOK PER OGNI VIDEO KAO (5 dic 2026, Giorgio: «non produrre piu' un ebook al giorno per YouTube: nel video metti la pubblicita'
dell'ebook piu' coerente come argomento tra quelli gia' fatti, con il link per comprarlo»).
Catalogo = ebook KAO IN VENDITA (sito kaopsicologia.it, dati/ebook.json: titolo, argomento, link Gumroad). Comprende anche gli ebook nati
dalla strategia social di KAO appena vengono messi in vendita (stesso catalogo). Gli ebook degli altri brand NON entrano (Gumroad separati).
La scelta di un video si salva in coach/ebook_scelti.json (titolo -> ebook): colonna nel video, descrizione e primo commento usano lo stesso ebook."""
import json, os, re, urllib.request

E = os.environ.get
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(R, 'coach', 'ebook_scelti.json')
CATALOGO = 'https://raw.githubusercontent.com/gggweb23-gif/kaopsicologia-sito/main/dati/ebook.json'


def _chiave(t):
    return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()


def catalogo():
    cat = json.load(urllib.request.urlopen(CATALOGO, timeout=60))
    cart = os.path.join(R, 'kao_copertine', 'ebook')
    fuori = []
    for x in cat:
        cop = sorted(f for f in os.listdir(cart) if f.startswith(x['nome'] + '_copertina') and f.endswith('.jpg')) if os.path.isdir(cart) else []
        x['copertina'] = os.path.join(cart, cop[0]) if cop else ''
        if x.get('link') and x['copertina']:
            fuori.append(x)
    return fuori


def scegli(titolo_video):
    """Ritorna l'ebook (dict con titolo, link, copertina) per il video; None se non si riesce. Stessa risposta per lo stesso titolo."""
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    k = _chiave(titolo_video)
    cat = catalogo()
    if k in cache:
        x = next((c for c in cat if c['slug'] == cache[k]['slug']), None)
        if x:
            return x
    if not cat or not E('ANTHROPIC_API_KEY'):
        return None
    elenco = '\n'.join(f"{c['slug']} | {c['titolo']} | {c.get('argomento', '')}" for c in cat)
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': 'claude-haiku-4-5-20251001', 'max_tokens': 60, 'temperature': 0, 'messages': [{'role': 'user', 'content':
            f'Video YouTube di psicologia: «{titolo_video}». Tra questi ebook (slug | titolo | argomento) scegli quello con l\'argomento PIU\' VICINO al video, '
            f'quello che chi ha visto il video vorrebbe comprare. Rispondi SOLO con lo slug esatto.\n{elenco}'}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    r = ''.join(b.get('text', '') for b in json.loads(urllib.request.urlopen(req, timeout=60).read())['content'] if b.get('type') == 'text').strip()
    x = next((c for c in cat if c['slug'] == r), None) or next((c for c in cat if c['slug'] in r), None)
    if x:
        cache[k] = {'slug': x['slug'], 'titolo_ebook': x['titolo'], 'video': titolo_video}
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        json.dump(cache, open(CACHE, 'w'), ensure_ascii=False, indent=1)
    return x


if __name__ == '__main__':
    import sys
    print(json.dumps(scegli(' '.join(sys.argv[1:])), ensure_ascii=False, indent=1))
