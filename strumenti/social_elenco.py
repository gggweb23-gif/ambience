"""Elenca gli ultimi post Instagram e Facebook di un brand (solo lettura). 10 dic 2026."""
import os, sys
os.environ.setdefault('NOME', 'kao')
sys.argv = [sys.argv[0]]
import importlib.util
spec = importlib.util.spec_from_file_location('sf', 'strumenti/social_frasi.py'); sf = importlib.util.module_from_spec(spec); spec.loader.exec_module(sf)
C, api = sf.C, sf.api
print('== Instagram', sf.NOME)
for m in api(f"{C['ig_id']}/media", fields='id,timestamp,media_type,caption,permalink', limit=20).get('data', []):
    print(m['timestamp'], m['media_type'], m['id'], m.get('permalink', ''), (m.get('caption') or '')[:40].replace('\n', ' '))
print('== Facebook', sf.NOME)
for p in api(f"{C['page_id']}/posts", fields='id,created_time,message', limit=20).get('data', []):
    print(p['created_time'], p['id'], (p.get('message') or '')[:40].replace('\n', ' '))
