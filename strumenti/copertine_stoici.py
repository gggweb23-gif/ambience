#!/usr/bin/env python3
"""COPERTINE AUGUSTO MINDSET CON GLI STOICI (14 dic 2026, Giorgio: «per quelli di filosofia mettere gli stoici, che danno
piu' credibilita' al progetto»). Costo zero: foto vere di busti antichi da Wikimedia Commons, SOLO pubblico dominio o CC0
(si possono usare in un prodotto in vendita senza obblighi). Le licenze CC-BY/CC-BY-SA vengono scartate.
Si sostituisce solo l'illustrazione della copertina (pagina 1 del PDF): titolo, scritte e sigillo restano identici
perche' l'immagine viene rimpiazzata dentro il PDF (replace_image) e tutto quello che sta sopra resta sopra.
Ingresso: /tmp/ebook/<nome>/*.pdf (decifrato dal workflow). Uscita: annunci/copertine_persone/<nome>.jpg (anteprima 1600 px)
e annunci/copertine_persone/<nome>_foto.jpg; crediti in annunci/copertine_persone/crediti_stoici.json.
Il PDF dell'ebook NON viene toccato (la copertina nuova serve per KDP; per Gumroad decide Giorgio)."""
import glob, io, json, os, sys, urllib.parse, urllib.request
import pymupdf
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'annunci', 'copertine_persone'); os.makedirs(OUT, exist_ok=True)
# ebook -> stoico (ricerca su Commons, in ordine di preferenza)
STOICO = {
    'augusto_dieci_abitudini': ['Marcus Aurelius bust', 'Marcus Aurelius Glyptothek', 'Marc Aurele buste'],
    'augusto_disciplina_motivazione': ['Seneca bust', 'Seneca Antikensammlung Berlin', 'Pseudo-Seneca bust'],
    'augusto_non_mollare': ['Marcus Aurelius bust Louvre', 'Zeno of Citium bust', 'Chrysippus bust'],
}
LIBERE = ('public domain', 'pd', 'cc0', 'cc-zero', 'pdm')
UA = {'User-Agent': 'ambience-copertine/1.0 (libri; contatto via GitHub)'}


def cerca(q):
    u = ('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=25'
         '&prop=imageinfo&iiprop=url|size|extmetadata|mime&iiurlwidth=2000&gsrsearch=' + urllib.parse.quote(q + ' filetype:bitmap'))
    pagine = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)).get('query', {}).get('pages', {})
    buone = []
    for p in pagine.values():
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
        lic = (md.get('LicenseShortName', {}).get('value') or '').lower()
        if ii.get('mime') != 'image/jpeg' or min(ii.get('width', 0), ii.get('height', 0)) < 1400:
            continue
        if not any(l in lic for l in LIBERE) or 'by' in lic.replace('public domain', ''):
            continue
        buone.append({'titolo': p['title'], 'url': ii.get('thumburl') or ii['url'], 'pagina': ii.get('descriptionurl'),
                      'licenza': md.get('LicenseShortName', {}).get('value'), 'lato': ii['width'] * ii['height']})
    return sorted(buone, key=lambda x: -x['lato'])


def ritaglia(im, w, h):
    """Riempie il riquadro: taglio centrato in larghezza, in alto in altezza (il volto del busto sta in alto)."""
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = min(int((im.height - h) * 0.25), im.height - h)
    return im.crop((x, y, x + w, y + h))


crediti_p = os.path.join(OUT, 'crediti_stoici.json')
crediti = json.load(open(crediti_p)) if os.path.exists(crediti_p) else {}
fatti = 0
for nome, query in STOICO.items():
    if os.environ.get('SOLO') and nome not in os.environ['SOLO'].split(','):
        continue
    pdf = (glob.glob(f'/tmp/ebook/{nome}/**/*.pdf', recursive=True) or glob.glob(f'/tmp/ebook/{nome}/*.pdf'))
    if not pdf:
        print('manca il PDF di', nome); continue
    scelta = next((c for q in query for c in cerca(q) if c['titolo'] not in [v['titolo'] for v in crediti.values()]), None)
    if not scelta:
        print('nessuna foto libera per', nome); continue
    foto = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(scelta['url'], headers=UA), timeout=120).read())).convert('RGB')
    doc = pymupdf.open(pdf[0]); pag = doc[0]
    imm = sorted(pag.get_image_info(xrefs=True), key=lambda i: -(i['bbox'][2] - i['bbox'][0]) * (i['bbox'][3] - i['bbox'][1]))
    if not imm or not imm[0]['xref']:
        print('nessuna illustrazione in copertina', nome); continue
    x0, y0, x1, y1 = imm[0]['bbox']; w, h = imm[0]['width'], imm[0]['height']
    nuova = ritaglia(foto, max(w, round((x1 - x0) * 300 / 72)), max(h, round((y1 - y0) * 300 / 72)))
    buf = io.BytesIO(); nuova.save(buf, 'JPEG', quality=92)
    pag.replace_image(imm[0]['xref'], stream=buf.getvalue())
    pix = pag.get_pixmap(dpi=300)
    cop = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
    cop.save(os.path.join(OUT, nome + '.jpg'), quality=93)
    nuova.save(os.path.join(OUT, nome + '_foto.jpg'), quality=92)
    crediti[nome] = scelta; fatti += 1
    print(nome, '->', scelta['titolo'], '|', scelta['licenza'])
json.dump(crediti, open(crediti_p, 'w'), ensure_ascii=False, indent=1)
print('FATTO', fatti, 'copertine, spesa 0 $')
