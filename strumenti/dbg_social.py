import os,sys,json
sys.argv=['x']; os.environ['MODO']='stato_x'
exec(open('strumenti/social_pubblica.py').read().split("if __name__ == '__main__':")[0])
for m in api(f"{C['ig_id']}/media", fields='id,caption,comments_count', limit=3).get('data', []):
    print('MEDIA', m['id'], m.get('comments_count'))
    try: print(json.dumps(api(f"{m['id']}/comments", fields='id,text,username,from', limit=50))[:600])
    except Exception as e: print('ERR', e)
try: print('PERM', json.dumps(api('me/permissions'))[:800])
except Exception as e: print('PERMERR', str(e)[:200])
