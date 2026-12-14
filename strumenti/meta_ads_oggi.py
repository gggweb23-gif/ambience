import os,json,urllib.request,urllib.parse
T=os.environ['META_USER_TOKEN'];G='https://graph.facebook.com/v21.0/'
def get(p,**q):
    q['access_token']=T
    try: return json.load(urllib.request.urlopen(G+p+'?'+urllib.parse.urlencode(q),timeout=60))
    except urllib.error.HTTPError as e: return {'errore':json.load(e).get('error',{}).get('message')}
acc=get('me/adaccounts',fields='name,account_status,disable_reason,spend_cap,amount_spent,currency',limit=50)
if 'errore' in acc: print('ERRORE account:',acc['errore']);raise SystemExit
for a in acc.get('data',[]):
    print(f"\n=== {a['name']} | stato account {a['account_status']} (1=attivo) | motivo blocco {a.get('disable_reason')} | tetto {a.get('spend_cap')} | speso totale {a.get('amount_spent')} {a.get('currency')}")
    c=get(a['id']+'/campaigns',fields='name,effective_status,daily_budget',limit=50)
    for x in c.get('data',[]):
        i=get(x['id']+'/insights',date_preset='today',fields='spend,impressions,clicks,actions')
        d=(i.get('data') or [{}])[0]
        print(f" - {x['name']} | {x['effective_status']} | budget/g {x.get('daily_budget')} | OGGI spesa {d.get('spend','0')} imp {d.get('impressions','0')} click {d.get('clicks','0')}")
    ad=get(a['id']+'/ads',fields='name,effective_status,ad_review_feedback',limit=50)
    for x in ad.get('data',[]):
        if x['effective_status'] not in ('ACTIVE','PAUSED','CAMPAIGN_PAUSED','ADSET_PAUSED'): print(f"   ! annuncio {x['name']}: {x['effective_status']} {x.get('ad_review_feedback','')}")
