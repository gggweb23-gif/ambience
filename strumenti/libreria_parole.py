#!/usr/bin/env python3
"""PAROLE CHIAVE LIBRERIA (4 dic 2026, Giorgio): «tutto parte da cio' che la gente comune cerca di piu'», perche' poi si vende l'ebook collegato.
Gratis, senza account Google Ads:
 1) Google Trends Italia (ultimi 12 mesi): interesse relativo delle macro categorie e dei loro temi, tutto riportato sulla stessa scala
    con una parola di riferimento comune (ANCORA), cosi' i numeri si confrontano tra categorie diverse.
 2) Suggerimenti di ricerca di Google Italia (quello che la gente scrive davvero): per ogni tema, tema + a..z e domande «come / perche' / cosa».
Uscita: strategia/libreria_parole.json = per categoria: interesse Trends, temi in classifica, le 60 ricerche reali piu' frequenti.
Env: CATEGORIE (json opzionale per sostituire l'elenco)."""
import json, os, random, string, time, urllib.parse, urllib.request

CATEGORIE = json.loads(os.environ.get('CATEGORIE') or 'null') or {
    'psicologia_relazioni': ['psicologia', 'relazioni', 'narcisista', 'autostima', 'ansia', 'amore'],
    'soldi_risparmio': ['risparmiare', 'soldi', 'investire', 'guadagnare', 'risparmio', 'debiti'],
    'mindset_crescita': ['motivazione', 'disciplina', 'crescita personale', 'abitudini', 'procrastinazione', 'mentalità'],
    'salute_benessere': ['dimagrire', 'dieta', 'dormire', 'stanchezza', 'energia', 'stress'],
    'lavoro_carriera': ['lavoro', 'colloquio di lavoro', 'curriculum', 'cambiare lavoro', 'stipendio', 'carriera'],
    'fitness_corpo': ['allenamento', 'palestra', 'addominali', 'pancia piatta', 'camminare', 'postura'],
    'cucina_alimentazione': ['ricette', 'mangiare sano', 'meal prep', 'colazione', 'proteine', 'digiuno intermittente'],
    'genitori_figli': ['figli', 'bambini', 'genitori', 'adolescenti', 'capricci', 'neonato'],
    'spiritualita': ['meditazione', 'manifestazione', 'legge di attrazione', 'oroscopo', 'mindfulness', 'gratitudine'],
    'comunicazione_carisma': ['comunicazione', 'parlare in pubblico', 'carisma', 'linguaggio del corpo', 'timidezza', 'persuasione'],
}
ANCORA = 'meteo'   # parola molto cercata e stabile: serve solo a mettere tutte le richieste Trends sulla stessa scala


def suggerimenti(q):
    u = 'https://suggestqueries.google.com/complete/search?' + urllib.parse.urlencode({'client': 'firefox', 'hl': 'it', 'gl': 'it', 'q': q})
    for t in range(3):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read().decode('utf-8', 'ignore'))[1]
        except Exception:
            time.sleep(2 + t * 3)
    return []


def trends(parole):
    """Media dell'interesse Trends Italia 12 mesi, sulla scala dell'ANCORA (ANCORA = 100). None se Trends non risponde."""
    try:
        from pytrends.request import TrendReq
    except Exception:
        return {}
    pt, out = TrendReq(hl='it-IT', tz=-60, retries=3, backoff_factor=2), {}
    for i in range(0, len(parole), 4):
        gruppo = parole[i:i + 4]
        for t in range(4):
            try:
                pt.build_payload(gruppo + [ANCORA], timeframe='today 12-m', geo='IT')
                df = pt.interest_over_time(); a = df[ANCORA].mean() or 1
                for p in gruppo:
                    out[p] = round(100 * df[p].mean() / a, 2)
                break
            except Exception as e:
                print('  trends attesa', gruppo, str(e)[:60], flush=True); time.sleep(20 + 20 * t)
        time.sleep(random.uniform(4, 8))
    return out


ris = {}
tutti_temi = [t for v in CATEGORIE.values() for t in v]
tr = trends(tutti_temi)
print('trends letti', len(tr), 'di', len(tutti_temi), flush=True)
for cat, temi in CATEGORIE.items():
    conta = {}
    for t in temi:
        for k, q in enumerate([t + ' '] + [t + ' ' + c for c in string.ascii_lowercase] + ['come ' + t, 'perché ' + t, 'cosa ' + t, 'come ' + t.split()[0]]):
            for pos, s in enumerate(suggerimenti(q)):
                s = s.lower().strip()
                conta[s] = conta.get(s, 0) + (10 - pos) * (3 if k == 0 else 1)   # primi suggerimenti = piu' cercati
            time.sleep(0.25)
    top = sorted(conta, key=lambda s: -conta[s])[:60]
    temi_tr = {t: tr.get(t) for t in temi}
    ris[cat] = {'temi_trends': dict(sorted(temi_tr.items(), key=lambda x: -(x[1] or 0))),
                'trends_totale': round(sum(v for v in temi_tr.values() if v), 2) if tr else None,
                'ricerche_reali': len(conta), 'top_ricerche': top}
    print(cat, ris[cat]['trends_totale'], len(conta), top[:8], flush=True)
os.makedirs('strategia', exist_ok=True)
json.dump({'data': time.strftime('%Y-%m-%d'), 'ancora_trends': ANCORA, 'categorie': ris}, open('strategia/libreria_parole.json', 'w'), ensure_ascii=False, indent=1)
print('FATTO classifica:', sorted(((v['trends_totale'] or 0), k) for k, v in ris.items())[::-1])
