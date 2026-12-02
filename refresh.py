"""Hourly job: read @malkakpg comments + tagged posts, score, write data.json (usernames and points only)."""
import json,os,urllib.request,urllib.parse,datetime as dt
import score
G='https://graph.facebook.com/v23.0'; IG='17841457578720252'; T=os.environ['IG_TOKEN'].strip()
def get(path,**p):
    p['access_token']=T
    u=path if path.startswith('http') else f'{G}/{path}?'+urllib.parse.urlencode(p)
    return json.load(urllib.request.urlopen(u,timeout=30))
def pages(path,**p):
    d=get(path,**p)
    while True:
        yield from d.get('data',[])
        n=d.get('paging',{}).get('next')
        if not n: return
        d=get(n)
comments=[]
for m in pages(f'{IG}/media',fields='id,timestamp,comments_count',limit=50):
    if not m.get('comments_count'): continue
    for c in pages(f'{m["id"]}/comments',fields='id,username,text,timestamp,replies{id,username,text,timestamp}',limit=50):
        comments.append({'username':c.get('username',''),'text':c.get('text',''),'post_id':m['id'],'timestamp':c['timestamp'][:19]})
        for r in c.get('replies',{}).get('data',[]):
            comments.append({'username':r.get('username',''),'text':r.get('text',''),'post_id':m['id'],'timestamp':r['timestamp'][:19]})
approved=[]
if os.path.exists('photos.json'): approved=json.load(open('photos.json'))
now=dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).replace(tzinfo=None)
res=score.score(comments,now,approved); res['updated']=now.isoformat(timespec='minutes'); res['week_start']=str(score.week_start(now))
json.dump(res,open('data.json','w'),indent=1); print('ok',len(res['all']),'people')
