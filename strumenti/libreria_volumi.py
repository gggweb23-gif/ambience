#!/usr/bin/env python3
"""VOLUMI DI RICERCA GOOGLE (4 dic 2026, Giorgio: «usa un servizio Apify per Google Ads»): volumi mensili Italia dal Keyword Planner
di Google Ads tramite l'attore Apify adyg/keyword-search-volume (~0,004 $ a parola + 0,15 $ a richiesta). Gli altri dati gratis
(suggerimenti Google) sono in strategia/libreria_parole.json.
Uscita: strategia/libreria_volumi.json {categoria: {parola: volume, cpc}} + totale per categoria. Env: APIFY_TOKEN, PAROLE (json opzionale)."""
import json, os, urllib.request
TOK = (os.environ.get('APIFY_TOKEN') or '').strip()
PAROLE = json.loads(os.environ.get('PAROLE') or 'null') or {
    'psicologia_relazioni': ['psicologia', 'narcisista', 'autostima', 'ansia', 'relazione tossica', 'dipendenza affettiva', 'come dimenticare una persona', 'stili di attaccamento', 'manipolazione psicologica', 'gelosia', 'tradimento', 'ansia da prestazione'],
    'soldi_risparmio': ['risparmiare', 'come risparmiare soldi', 'guadagnare online', 'come guadagnare soldi', 'investire', 'investire in etf', 'educazione finanziaria', 'budget familiare', 'debiti', 'fondo emergenza', 'reddito passivo', 'come risparmiare sulla spesa'],
    'mindset_crescita': ['motivazione', 'disciplina', 'crescita personale', 'abitudini atomiche', 'procrastinazione', 'mentalità vincente', 'come essere più produttivi', 'stoicismo', 'forza di volontà', 'come cambiare vita', 'gestione del tempo', 'autodisciplina'],
    'dimagrire_forma': ['dimagrire', 'come dimagrire', 'dimagrire pancia', 'dieta per dimagrire', 'pancia piatta', 'camminare fa dimagrire', 'dimagrire velocemente', 'dimagrire in menopausa', 'esercizi addominali', 'allenamento a casa', 'digiuno intermittente', 'dimagrire senza dieta'],
    'lavoro_carriera': ['colloquio di lavoro', 'colloquio di lavoro domande e risposte', 'curriculum vitae', 'cambiare lavoro', 'cambiare lavoro a 40 anni', 'lavoro da casa', 'come chiedere un aumento', 'stipendio', 'lettera di presentazione', 'trovare lavoro', 'linkedin', 'licenziarsi'],
    'genitori_figli': ['capricci bambini', 'adolescenti', 'educare i figli', 'neonato piange', 'genitori', 'bambini che non dormono', 'figli adolescenti ribelli', 'come educare un bambino', 'svezzamento', 'bambino non mangia', 'autostima bambini', 'genitori separati'],
    'benessere_sonno': ['dormire', 'insonnia', 'come addormentarsi', 'stanchezza', 'stress', 'ansia notturna', 'meditazione', 'stanchezza cronica'],
    'spiritualita': ['legge di attrazione', 'manifestazione', 'meditazione guidata', 'oroscopo', 'mindfulness', 'gratitudine'],
    'comunicazione_carisma': ['linguaggio del corpo', 'parlare in pubblico', 'comunicazione assertiva', 'timidezza', 'carisma', 'persuasione'],
}
tutte = sorted({p for v in PAROLE.values() for p in v})
u = f'https://api.apify.com/v2/acts/adyg~keyword-search-volume/run-sync-get-dataset-items?token={TOK}&timeout=600&maxTotalChargeUsd=2'
dati = {'keywords': tutte, 'location': 'Italy', 'language': 'Italian'}
r = json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(dati).encode(), headers={'Content-Type': 'application/json'}, method='POST'), timeout=660))
vol = {(x.get('keyword') or '').lower(): x for x in r}
out = {}
for cat, ps in PAROLE.items():
    righe = {p: {'volume': (vol.get(p) or {}).get('search_volume'), 'cpc': (vol.get(p) or {}).get('cpc'),
                 'concorrenza': (vol.get(p) or {}).get('competition')} for p in ps}
    out[cat] = {'totale': sum(v['volume'] or 0 for v in righe.values()), 'parole': dict(sorted(righe.items(), key=lambda x: -(x[1]['volume'] or 0)))}
    print(cat, out[cat]['totale'], [(p, v['volume'], v['cpc']) for p, v in list(out[cat]['parole'].items())[:5]], flush=True)
os.makedirs('strategia', exist_ok=True)
json.dump({'fonte': 'Google Ads Keyword Planner via Apify adyg/keyword-search-volume, Italia', 'categorie': out}, open('strategia/libreria_volumi.json', 'w'), ensure_ascii=False, indent=1)
print('FATTO', len(r), 'righe')
