"""Ebook KAO in inglese, «KAO Psychology» (2 dic 2026, Giorgio): traduzione ADATTATA dell'ebook gia' fatto.
Testo e copertina tradotti con Claude, illustrazioni identiche (non hanno scritte). Uscita: /tmp/ebook/en/
(ebook.html, copertina.html, ebook_en.pdf, scheda_en.json). Regole: sempre «ebook», mai «guide» o «manual»."""
import json, os, re, subprocess, sys, urllib.request

E = os.environ.get
OUT = '/tmp/ebook'; EN = f'{OUT}/en'; os.makedirs(EN, exist_ok=True)
MODELLO = E('MODELLO') or 'claude-sonnet-5-5'
spesa = []
log = lambda *a: print(*a, flush=True)


def claude(prompt, max_tokens=16000):
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', method='POST', data=json.dumps({
        'model': MODELLO, 'max_tokens': max_tokens, 'messages': [{'role': 'user', 'content': prompt}]}).encode(),
        headers={'x-api-key': E('ANTHROPIC_API_KEY', ''), 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=900).read())
    u = j.get('usage') or {}
    d = u.get('input_tokens', 0) * 3e-6 + u.get('output_tokens', 0) * 15e-6
    spesa.append(round(d, 4)); log(f'Claude {d:.3f} $', j.get('stop_reason'))
    if j.get('stop_reason') != 'end_turn':
        sys.exit('traduzione troncata: ebook non generato')
    return ''.join(b.get('text', '') for b in j['content'] if b.get('type') == 'text').strip()


REGOLE = ("You are a professional translator and a psychologist who writes self-help books for an American and British audience. "
          "Translate from Italian into natural, warm, fluent English (US spelling), ADAPTING rather than translating word by word: "
          "idioms, everyday examples and small cultural details must feel native to an English-speaking reader (keep the psychology exactly the same, "
          "never invent studies, data or quotes; real names of researchers stay as they are). Address the reader as «you». "
          "When the text refers to the book itself, always call it «ebook» (this ebook, in this ebook), NEVER «guide», «manual» or «handbook». "
          "Use straight English quotes “ ” instead of « ». ")


def fragmento(html, nota=''):
    r = claude(REGOLE + nota + "\nThe input is an HTML fragment: keep EVERY tag, attribute, class and src exactly as it is, translate only the visible text. "
               "Reply with the translated HTML fragment only, nothing else.\n\n" + html)
    r = re.sub(r'^```(?:html)?\s*|\s*```$', '', r)
    if r.count('<') < html.count('<') * 0.9:
        sys.exit('traduzione con tag persi: ebook non generato')
    return r


# 1) scheda: titolo, sottotitolo, promessa (titolo pensato per chi compra: il risultato, non una traduzione letterale)
s = json.load(open(f'{OUT}/scheda.json'))
sch = json.loads(re.sub(r'^```(?:json)?\s*|\s*```$', '', claude(REGOLE + """
Adapt these book texts for English-language buyers on Etsy and Amazon. Title: max 7 words, the result or the insight the reader gets, inviting, no clickbait
(if the Italian title has a number of days or weeks keep it). Subtitle: max 20 words, fluent. Also translate the YouTube video title.
Reply ONLY with JSON: {"titolo": "...", "sottotitolo": "...", "promessa": "...", "video": "..."}
""" + json.dumps({k: s[k] for k in ('titolo', 'sottotitolo', 'promessa', 'video')}, ensure_ascii=False), 3000)))
log('titolo EN:', sch['titolo'])

# 2) testo dell'ebook, una sezione alla volta (la copertina interna resta: la pagina 1 viene sostituita)
h = open(f'{OUT}/ebook.html').read()
# markdown rimasto nel testo italiano (*corsivo*, **grassetto**) -> tag veri prima di tradurre
h = re.sub(r'\*\*(?!\s)(.+?)(?<!\s)\*\*', r'<b>\1</b>', h)
h = re.sub(r'(?<![\w*])\*(?!\s)([^*<>]+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', h)
testa, corpo = h.split('<body', 1)
inizio = corpo.index('<section')
pezzi = re.split(r'(?=<section)', corpo[inizio:])
tradotti = []
pezzi = [p for p in pezzi if p.strip()]   # 2 dic: un pezzo vuoto faceva rispondere a Claude «manca il testo»
for i, p in enumerate(pezzi, 1):
    tradotti.append(fragmento(p)); log('sezione', i, 'di', len(pezzi))
h_en = testa.replace('lang="it"', 'lang="en"') + '<body' + corpo[:inizio] + ''.join(tradotti)
open(f'{EN}/ebook.html', 'w').write(h_en)

# 3) copertina: stessa grafica, testi in inglese
c = open(f'{OUT}/copertina.html').read()
st, body = c.split('</style>', 1)
body = fragmento(body, "This is a book cover. Fixed wording: the brand line is «KAO PSYCHOLOGY»; the round seal must read exactly "
                       "PRACTICAL<b>EBOOK</b>NOT JUST<br>A READ (keep those tags); chapter labels stay short and in capitals. "
                       f"The title must become: {sch['titolo']} (keep the same <br><i> split: second part in italics). Subtitle: {sch['sottotitolo']}. "
                       "The small label above the video title becomes «THE KAO PSYCHOLOGY COLLECTION» and the video title line becomes “Understand yourself. Enjoy who you are.” (English buyers do not watch the Italian channel). ")
open(f'{EN}/copertina.html', 'w').write(st + '</style>' + body)
# ultima pagina: niente rimando al canale italiano, marchio inglese
h_en = open(f'{EN}/ebook.html').read()
h_en = re.sub(r'<p>[^<]*(?:YouTube|youtube)[^<]*</p>', '<p>This ebook is part of the KAO Psychology collection: short, warm books that help you understand how your mind works and enjoy who you are.</p>', h_en, count=1)
h_en = re.sub(r'<p>https?://www\.youtube\.com[^<]*</p>', '', h_en).replace('KAO Psicologia', 'KAO Psychology')
open(f'{EN}/ebook.html', 'w').write(h_en)

# 4) controlli: niente guide/manual, niente asterischi, niente italiano rimasto
tutto = re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', ''.join(tradotti) + body, flags=re.S))
err = []
if re.search(r'\b(guide|manual|handbook)s?\b', tutto, re.I): err.append('guide/manual: ' + str(re.findall(r'.{30}\b(?:guide|manual|handbook)s?\b.{10}', tutto, re.I)[:3]))
if re.search(r'\*\S|\S\*', tutto): err.append('asterischi')
if re.search(r'paste the|HTML fragment|I\'ll return|Please provide', tutto): err.append('risposta di servizio di Claude dentro il testo')
ita = re.findall(r'\b(perché|della|nella|questo|anche|sono|essere|capitolo|esercizio)\b', tutto, re.I)
if len(ita) > 5: err.append(f'parole italiane rimaste: {ita[:8]}')
json.dump({**sch, 'tipo_originale': s.get('titolo'), 'spesa_dollari': round(sum(spesa), 3), 'controlli': err}, open(f'{EN}/scheda_en.json', 'w'), ensure_ascii=False, indent=1)
if err:
    sys.exit('CONTROLLI NON PASSATI: ' + ' | '.join(err))

# 5) PDF: copertina inglese + pagine dell'ebook (stesso metodo di ebook.py)
for nome, extra in (('ebook', ''), ('copertina', ",pageRanges:'1'")):
    subprocess.run(['node', '-e', f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{EN}/{nome}.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{EN}/{nome}.pdf',format:'A5',printBackground:true,preferCSSPageSize:true{extra}}});await b.close();}})()"""], check=True)
subprocess.run(f"cd {EN} && pdfseparate -f 2 ebook.pdf r_%03d.pdf && pdfunite copertina.pdf r_*.pdf ebook_en.pdf && rm r_*.pdf", shell=True, check=True)
log('FATTO', sch['titolo'], f'spesa {sum(spesa):.2f} $')
