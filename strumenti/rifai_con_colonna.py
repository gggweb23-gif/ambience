#!/usr/bin/env python3
"""4 dic 2026 (Giorgio): RIFA' un video KAO gia' caricato aggiungendo la colonna «L'EBOOK DI QUESTO VIDEO» (grafica approvata il 3 dic,
render_kao.colonna_ebook) SENZA rigenerare voce e immagini (costo zero): prende il video finale, aggiunge la colonna, lo ricarica con
titolo/descrizione/tag/uscita/copertina/playlist uguali, lascia PRIVATO il vecchio (non lo cancella) e sposta sul nuovo id i link
degli Short che puntavano al vecchio. Env: VIDEO_ID, FILE_URL, COPERTINA_EBOOK (percorso nel repo), THUMB (link copertina), YT_*."""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), 'strumenti'))
import render_kao as R
import dichiarazioni_yt as DICH

E = os.environ.get
OLD, URL, COP, THUMB = E('VIDEO_ID').strip(), E('FILE_URL').strip(), E('COPERTINA_EBOOK').strip(), E('THUMB', '').strip()
d = urllib.parse.urlencode({'client_id': E('YT_CLIENT_ID'), 'client_secret': E('YT_CLIENT_SECRET'), 'refresh_token': E('YT_REFRESH_TOKEN'), 'grant_type': 'refresh_token'}).encode()
tok = json.loads(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=d), timeout=60).read())['access_token']
H = {'Authorization': 'Bearer ' + tok}
Y = 'https://www.googleapis.com/youtube/v3/'


def api(url, corpo=None, tipo='application/json', metodo=None):
    dati = corpo if isinstance(corpo, bytes) else (json.dumps(corpo).encode() if corpo is not None else None)
    req = urllib.request.Request(url, data=dati, headers=dict(H, **({'Content-Type': tipo} if dati else {})), method=metodo or ('POST' if dati else 'GET'))
    return json.loads(urllib.request.urlopen(req, timeout=300).read() or b'{}')


v = api(Y + f'videos?part=snippet,status&id={OLD}')['items'][0]
sn, st = v['snippet'], v['status']
print('vecchio:', OLD, sn['title'], '| esce', st.get('publishAt'), flush=True)
L = 'lavoro_colonna'; os.makedirs(L, exist_ok=True)
base = os.path.join(L, 'finale.mp4'); R.scarica(URL, base, 1000000)
tot = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base]).decode())
kk = int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width', '-of', 'csv=p=0', base]).decode()) / 1920
png, ding, fru, tempi, FW, FH, CW = R.colonna_ebook(L, tot, kk, COP)
RW = FW - CW; RH = int(RW * 9 / 16) // 2 * 2
fin = '+'.join(f'between(t,{t},{t + R.COL_DUR})' for t in tempi)
ins = ['-i', base, '-loop', '1', '-t', f'{tot:.3f}', '-i', png]
fl = (f"[0:v]split=3[vm][va][vb];[va]scale={RW}:{FH}:force_original_aspect_ratio=increase,crop={RW}:{FH},boxblur=20:2,eq=brightness=-0.12[vbg];"
      f"[vb]scale={RW}:{RH}[vfg];[vbg][vfg]overlay=0:(H-h)/2,pad={FW}:{FH}:{CW}:0[vdx];[vdx][1:v]overlay=0:0[vcol];[vm][vcol]overlay=0:0:enable='{fin}'[vce]")
sn_ = []; k = 2
for f_, q in [(ding, t) for t in tempi] + [(fru, t + R.COL_DUR - 0.45) for t in tempi]:
    ins += ['-i', f_]; ms = int(q * 1000); fl += f";[{k}:a]adelay={ms}|{ms}[c{k}]"; sn_.append(f'[c{k}]'); k += 1
fl += f";[0:a]{''.join(sn_)}amix=inputs={len(sn_) + 1}:duration=first:normalize=0[a]"
out = os.path.join(L, 'con_colonna.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fl, '-map', '[vce]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{tot:.3f}', out], check=True)
for i, t in enumerate(tempi):   # fotogrammi di controllo
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t + 2), '-i', out, '-frames:v', '1', '-vf', 'scale=1280:-1', f'{L}/controllo_{i}.jpg'])
print('colonna ai secondi', tempi, '| durata', round(tot), flush=True)
if E('SOLO_PROVA', 'NO') == 'SI':
    sys.exit(0)
corpo = {'snippet': {k_: sn[k_] for k_ in ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage') if k_ in sn},
         'status': {'privacyStatus': 'private', 'publishAt': st.get('publishAt'), 'selfDeclaredMadeForKids': False,
                    'containsSyntheticMedia': st.get('containsSyntheticMedia', True)}}
# 5 dic 2026 (Giorgio, «errore gravissimo»): il video ricaricato con la colonna deve avere SUBITO in descrizione la riga dello stesso ebook
# della colonna (dopo il titolo); il primo commento con lo stesso link lo scrive primo_commento.py all'uscita.
try:
    import ebook_scelta as ES
    nome_cop = os.path.basename(COP).split('_copertina')[0]
    eb = next((x for x in ES.catalogo() if x['nome'] == nome_cop), None)
    d_ = corpo['snippet'].get('description', '')
    if eb and eb['link'] not in d_:
        r_ = [x for x in d_.split('\n') if not x.startswith('📚')]
        corpo['snippet']['description'] = r_[0] + '\n\n' + f"📚 L'EBOOK DI QUESTO VIDEO: «{eb['titolo']}» 👉 {eb['link']}" + '\n\n' + '\n'.join(r_[1:]).lstrip('\n')
        cache = json.load(open(ES.CACHE)) if os.path.exists(ES.CACHE) else {}
        cache[ES._chiave(sn['title'])] = {'slug': eb['slug'], 'titolo_ebook': eb['titolo'], 'video': sn['title']}
        json.dump(cache, open(ES.CACHE, 'w'), ensure_ascii=False, indent=1)
        print('ebook in descrizione:', eb['titolo'], flush=True)
    elif not eb:
        print('ATTENZIONE: ebook della colonna non trovato nel catalogo:', nome_cop, flush=True)
except Exception as e:
    print('ATTENZIONE: riga ebook NON messa in descrizione:', e, flush=True)
if not corpo['status']['publishAt']:
    corpo['status'].pop('publishAt')
loc = DICH.sessione('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', corpo,
                    dict(H, **{'Content-Type': 'application/json', 'X-Upload-Content-Type': 'video/mp4'}))
ris = json.loads(urllib.request.urlopen(urllib.request.Request(loc, data=open(out, 'rb').read(), method='PUT', headers={'Content-Type': 'video/mp4'}), timeout=3600).read())
NEW = ris['id']; print('NUOVO VIDEO:', NEW, flush=True)
DICH.nessuna_promozione(NEW, tok, ris)
if THUMB:
    try:
        img = urllib.request.urlopen(urllib.request.Request(THUMB, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
        api(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={NEW}', img, 'image/jpeg'); print('copertina ok', flush=True)
    except Exception as e:
        print('copertina NON caricata:', e, flush=True)
try:   # stesse playlist del vecchio
    for p in api(Y + 'playlists?part=snippet&mine=true&maxResults=50').get('items', []):
        its = api(Y + f"playlistItems?part=snippet&playlistId={p['id']}&videoId={OLD}").get('items', [])
        if its:
            api(Y + 'playlistItems?part=snippet', {'snippet': {'playlistId': p['id'], 'resourceId': {'kind': 'youtube#video', 'videoId': NEW}}})
            print('playlist:', p['snippet']['title'], flush=True)
except Exception as e:
    print('playlist NON aggiornate:', e, flush=True)
try:   # Short che rimandano al vecchio
    ch = api(Y + 'channels?part=contentDetails&mine=true')['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    ids = [i['contentDetails']['videoId'] for i in api(Y + f'playlistItems?part=contentDetails&playlistId={ch}&maxResults=30').get('items', [])]
    for it in api(Y + 'videos?part=snippet&id=' + ','.join(i for i in ids if i not in (OLD, NEW))).get('items', []):
        s = it['snippet']
        if OLD in s.get('description', ''):
            s['description'] = s['description'].replace(OLD, NEW)
            api(Y + 'videos?part=snippet', {'id': it['id'], 'snippet': {k_: s[k_] for k_ in ('title', 'description', 'tags', 'categoryId') if k_ in s}}, metodo='PUT')
            print('Short aggiornato:', it['id'], flush=True)
except Exception as e:
    print('Short NON aggiornati:', e, flush=True)
api(Y + 'videos?part=status', {'id': OLD, 'status': {'privacyStatus': 'private', 'selfDeclaredMadeForKids': False}}, metodo='PUT')
print('vecchio lasciato PRIVATO (non cancellato):', OLD, flush=True)
open('NUOVO_ID', 'w').write(NEW)
