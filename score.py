"""Scoring for Malka Regulars."""
import json, re, sys, datetime as dt
PTS_COMMENT=10; PTS_TAG=15; CAP_PER_POST=3
PTS_PHOTO=50; PHOTO_CAP_PER_WEEK=2
OWNER={'malkakpg'}
START=dt.datetime(2026,12,3)
def week_start(d):
    d=d.date(); return d=d.date(); return d-dt.timedelta(days=(d.weekday()-3)%7))
def score(comments, now, photos=()):
    ws=week_start(now); tot={}
    for c in comments:
        u=c['username'].lower()
        if u in OWNER: continue
        t=dt.datetime.fromisoformat(c['timestamp'])
        if t<START: continue
        tags={m.lower() for m in re.findall(r'@([A-Za-z0-9._]+)',c['text'])}-{u}-OWNER
        for scope in ('all','week'):
            if scope=='week' and week_start(t)!=ws: continue
            r=tot.setdefault((scope,u),{'username':u,'comments':0,'tags':0,'photos':0,'posts':{}})
            n=r['posts'].get(c['post_id'],0)
            if n>=CAP_PER_POST: continue
            r['posts'][c['post_id']]=n+1; r['comments']+=1
            if tags: r['tags']+=1
    for p in photos:
        if p.get('status',('approved' if p.get('approved') else 'pending'))!='approved': continue
        u=p['username'].lower(); t=dt.datetime.fromisoformat(p['timestamp'])
        if t<START: continue
        for scope in ('all','week'):
            if scope=='week' and week_start(t)!=ws: continue
            r=tot.setdefault((scope,u),{'username':u,'comments':0,'tags':0,'photos':0,'posts':{}})
            r.setdefault('photos',0)
            if scope=='week' and r['photos']>=PHOTO_CAP_PER_WEEK: continue
            r['photos']+=1
    out={}
    for scope in ('all','week'):
        rows=[r for (s,u),r in tot.items() if s==scope]
        for r in rows: r['points']=r['comments']*PTS_COMMENT+r['tags']*PTS_TAG+r['photos']*PTS_PHOTO; r.pop('posts')
        rows.sort(key=lambda r:(-r['points'],r['username']))
        for i,r in enumerate(rows,1): r['rank']=i
        out[scope]=rows
    return out
