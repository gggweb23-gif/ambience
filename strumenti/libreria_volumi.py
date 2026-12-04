#!/usr/bin/env python3
"""VOLUMI DI RICERCA GOOGLE (4 dic 2026, Giorgio: «usa un servizio Apify per Google Ads»): volumi mensili Italia dal Keyword Planner
di Google Ads tramite l'attore Apify adyg/keyword-search-volume (~0,004 $ a parola + 0,15 $ a richiesta). Gli altri dati gratis
(suggerimenti Google) sono in strategia/libreria_parole.json.
Uscita: strategia/libreria_volumi.json {categoria: {parola: volume, cpc}} + totale per categoria. Env: APIFY_TOKEN, PAROLE (json opzionale)."""
import json, os, urllib.request
TOK = (os.environ.get('APIFY_TOKEN') or '').strip()
PAROLE = json.loads(os.environ.get('PAROLE') or 'null') or (json.load(open(os.environ['FILE'])) if os.environ.get('FILE') else None) or {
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
def prova(attore, dati):
    u = f'https://api.apify.com/v2/acts/{attore}/run-sync-get-dataset-items?token={TOK}&timeout=600&maxTotalChargeUsd=4'
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(dati).encode(), headers={'Content-Type': 'application/json'}, method='POST'), timeout=660))
    except Exception as e:
        print('  attore non riuscito', attore, str(e)[:120], flush=True); return []
# 4 dic: piu' attori in ordine (se uno non esiste o non risponde si passa al successivo)
r = prova('saliga~keyword-search-volume', {'keywords': tutte, 'countries': ['IT'], 'mode': 'volume', 'language': 'it'}) \
    or prova('adyg~keyword-search-volume', {'keywords': tutte, 'location': 'IT', 'language': 'it'})
print('esempio riga:', json.dumps(r[0], ensure_ascii=False)[:600] if r else 'nessuna', flush=True)
def v_(x):
    for k in ('search_volume', 'searchVolume', 'avgMonthlySearches', 'avg_monthly_searches', 'volume'):
        if x.get(k) is not None:
            return x.get(k)
vol = {(x.get('keyword') or x.get('text') or '').lower(): dict(x, search_volume=v_(x)) for x in r}
out = {}
for cat, ps in PAROLE.items():
    righe = {p: {'volume': (vol.get(p) or {}).get('search_volume'), 'cpc': (vol.get(p) or {}).get('cpc') or (vol.get(p) or {}).get('cpcUsd'),
                 'concorrenza': (vol.get(p) or {}).get('competition')} for p in ps}
    tot = sum(v['volume'] or 0 for v in righe.values())
    # 4 dic: il costo per clic misura quanto vale chi cerca (le aziende pagano di piu' dove la gente compra): media pesata sui volumi
    cpc = sum((v['volume'] or 0) * (v['cpc'] or 0) for v in righe.values()) / tot if tot else 0
    out[cat] = {'totale': tot, 'cpc_medio': round(cpc, 2), 'valore': round(tot * cpc), 'parole': dict(sorted(righe.items(), key=lambda x: -(x[1]['volume'] or 0)))}
    print(cat, out[cat]['totale'], out[cat]['cpc_medio'], [(p, v['volume'], v['cpc']) for p, v in list(out[cat]['parole'].items())[:5]], flush=True)
os.makedirs('strategia', exist_ok=True)
json.dump({'fonte': 'Google Ads Keyword Planner via Apify adyg/keyword-search-volume, Italia', 'categorie': out}, open(os.environ.get('USCITA') or 'strategia/libreria_volumi.json', 'w'), ensure_ascii=False, indent=1)
print('FATTO', len(r), 'righe')
