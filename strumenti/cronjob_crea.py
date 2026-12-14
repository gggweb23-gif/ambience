#!/usr/bin/env python3
"""CRON-JOB.ORG: crea i lanci all'ora esatta (14 dic 2026, Giorgio). Legge strategia/cronjob.json e crea su cron-job.org
i lanci che mancano (stesso titolo = gia' fatto, non si tocca). Ogni lancio fa POST al dispatch del workflow GitHub.
Chiavi solo nei secret GitHub (le inserisce Giorgio): CRONJOB_API_KEY (cron-job.org) e CRON_GH_TOKEN (token GitHub
«cron-job ambience», solo Actions). Le chiavi non vengono mai scritte nei log."""
import json, os, time, urllib.request
E = os.environ.get
API = 'https://api.cron-job.org/jobs'
K = (E('CRONJOB_API_KEY') or '').strip(); T = (E('CRON_GH_TOKEN') or '').strip()
if not K or not T:
    raise SystemExit('mancano i secret CRONJOB_API_KEY o CRON_GH_TOKEN')
def chiama(metodo, dati=None):
    r = urllib.request.Request(API, data=json.dumps(dati).encode() if dati else None, method=metodo,
                               headers={'Authorization': 'Bearer ' + K, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=60).read() or b'{}')
esistenti = {j.get('title'): j for j in chiama('GET').get('jobs', [])}
print('lanci gia presenti:', sorted(esistenti))
for l in json.load(open('strategia/cronjob.json'))['lanci']:
    if l['titolo'] in esistenti:
        print('gia presente, non tocco:', l['titolo']); continue
    job = {'title': l['titolo'], 'enabled': True, 'saveResponses': False, 'requestMethod': 1,
           'url': f"https://api.github.com/repos/gggweb23-gif/ambience/actions/workflows/{l['workflow']}/dispatches",
           'schedule': {'timezone': 'Europe/Rome', 'expiresAt': 0, 'hours': l['ore'], 'minutes': l['minuti'],
                        'mdays': [-1], 'months': [-1], 'wdays': [-1]},
           'extendedData': {'headers': {'Authorization': 'Bearer ' + T, 'Accept': 'application/vnd.github+json',
                                        'User-Agent': 'cron-job-ambience'}, 'body': '{"ref":"main"}'}}
    r = chiama('PUT', {'job': job}); print('CREATO:', l['titolo'], 'id', r.get('jobId'))
    time.sleep(13)   # limite cron-job.org: 5 creazioni al minuto
