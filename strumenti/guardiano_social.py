#!/usr/bin/env python3
"""GUARDIANO DEL PIANO EDITORIALE SOCIAL (4 dic 2026, Giorgio: «verificare, pianificare e rispettare il piano editoriale stabilito»).
Oggi GitHub ha saltato per ore gli orari di social.yml (Reel 13:00 e post 17:00 di KAO non usciti). Questo controllo gira dentro
altri lavori orari: se in una coda social c'e' qualcosa con l'orario gia' passato e non ancora pubblicato, lancia social.yml in
modo 'recupero' (solo pubblicazione, niente risposte); se non c'e' nulla di dovuto non lancia niente (nessun giro a vuoto)."""
import datetime as dt, glob, json, os, subprocess
from zoneinfo import ZoneInfo
ora = dt.datetime.now(ZoneInfo('Europe/Rome')).strftime('%Y-%m-%d %H:%M')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dovuti = []
for f in glob.glob(f'{R}/social/coda_*.json'):
    for x in json.load(open(f)):
        if x.get('tipo') in ('reel', 'immagine', 'carosello') and not x.get('ig') and x.get('dopo', '9') <= ora and x.get('dopo', '') >= ora[:10]:
            dovuti.append((os.path.basename(f), x.get('tipo'), x.get('dopo'), x.get('gancio', '')[:40]))
print('ora', ora, '| dovuti e non usciti:', dovuti)
if dovuti:   # oggi solo KAO ha la coda attiva; con piu' brand social.yml andra' lanciato per ciascuno (NOME)
    subprocess.run(['gh', 'api', '-X', 'POST', f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/workflows/social.yml/dispatches",
                    '-f', 'ref=main', '-f', 'inputs[modo]=recupero'], check=True)
    print('RECUPERO LANCIATO')
