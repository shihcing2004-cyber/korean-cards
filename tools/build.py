"""Build every site version into docs/. Usage: python3 tools/build.py
content/ids.json locks card ids: an id is never reused or renumbered, because saved progress refers to it."""
import json, re, hashlib, shutil, sys, pathlib
import ko, opencc
ROOT=pathlib.Path(__file__).resolve().parent.parent; C=ROOT/'content'; OUT=ROOT/'docs'
tw=opencc.OpenCC('s2twp').convert
def hant(s):
    s=tw(s)
    for a,b in (('唯讀','只讀'),('單詞','單字'),('今天覆習','今天複習'),('臺','台'),('鍾','鐘'),('許可權','權限'),('東西后','東西後'),('新資訊','新訊息'),('公交車','公車'),('出租車','計程車'),('自行車','腳踏車')): s=s.replace(a,b)
    return s
lock=json.loads((C/'ids.json').read_text()) if (C/'ids.json').exists() else {}
def rows(f):
    ch=None
    for l in (C/f).read_text().splitlines():
        if not l.strip() or l[0] in '#=': continue
        if l[0]=='@': ch=l[1:]; yield ch,None; continue
        yield ch,l.split('|')
cards=[];chs=[];dup=set()
def cid(pre,k,fixed=None):
    kk=pre+':'+k
    if kk in dup: sys.exit('duplicate card '+kk)
    dup.add(kk)
    if kk not in lock:
        n=1+max([int(v[1:]) for q,v in lock.items() if q.startswith(pre+':')] or [0])
        lock[kk]=fixed or f'{pre}{n:03d}'
    return lock[kk]
def chapter(i,mod,name,daily=0): chs.append({'id':i,'mod':mod,'name':name,'daily':daily});return i
def add(pre,mod,ch,k,day=0,fixed=None,**f):
    f={'id':cid(pre,k,fixed),'mod':mod,'ch':ch,**f}
    if day: f['day']=day
    f['pron']=f.get('pron') or ' '.join(ko.say(re.sub('[^가-힣]','',x)) for x in ko.clean(f['say']).split() if re.search('[가-힣]',x)); f['rom']=ko.rom(f['pron'])
    cards.append(f)
# 40 sounds
last=None
for _,p in rows('kana.txt'):
    i,grp,let,name,syl,rom,how,w,wz,ex,ez=p
    if grp!=last: last=grp;c=chapter('ck%d'%(1+len(chs)),'kana',grp)
    add('k','kana',c,let,fixed=i,ko=let,zh=name,say=syl,r=rom,how=how,w=w,wz=wz,ex=ex,ez=ez)
# sound changes
rules={}
for l in (C/'rules.txt').read_text().splitlines():
    if l.startswith('='): a,b=l[1:].split('|');rules[a]=b;chapter('cr_'+str(len(rules)),'rule',a)
rn=list(rules);daily=False;d=0
def wk(pre,mod,d):
    n=(d-1)//7; i=f'{pre}d{n+1}'
    if not any(x['id']==i for x in chs): chapter(i,mod,f'每日新卡 {n*7+1}–{n*7+7}',1)
    return i
for ch,p in rows('rules.txt'):
    if p is None: daily=True;continue
    if daily: d+=1
    r,w,pr,zh,bad,why,ex,ez=p
    add('r','rule',wk('cr','rule',d) if daily else 'cr_%d'%(rn.index(r)+1),w,day=d,ko=w,zh=zh,say=w,pron=pr,rule=r,bad=bad.split(';'),why=why,ex=ex,ez=ez)
# words
for ch,p in rows('words.txt'):
    if p is None: c=ch.split(' ',1);chapter('c'+c[0],'word',c[1]);continue
    w,zh,ex,ez=p; add('w','word','c'+ch.split()[0],w,ko=w,zh=zh,say=w,ex=ex,ez=ez)
for n,(ch,p) in enumerate(rows('daily_words.txt')):
    w,zh,ex,ez=p;d=n//5+1;i=f'cwd{d}'
    if n%5==0: chapter(i,'word',f'每日新卡 第{d}天',1)
    add('w','word',i,w,day=d,ko=w,zh=zh,say=w,ex=ex,ez=ez)
# grammar
daily=False;n=0
for ch,p in rows('grammar.txt'):
    if p is None: daily=True;n=0;continue
    n+=1;g,sy,zh,q,qz,op,use,con,pol,ex,ez=p
    if daily: c=wk('cg','gram',n)
    else:
        c='cg%d'%((n-1)//5+1)
        if (n-1)%5==0: chapter(c,'gram','基础语法 %d'%((n-1)//5+1))
    add('g','gram',c,g,day=n if daily else 0,ko=g,zh=zh,say=sy,q=q,qz=qz,op=op.split(';'),use=use,con=con,pol=pol,ex=ex,ez=ez)
# sentences
daily=False;n=0;sc={}
for ch,p in rows('sentences.txt'):
    if p is None: daily=True;continue
    s,t,zh,why,ex,ez=p
    if daily: n+=1;c=wk('cs','sent',n)
    else:
        if s not in sc: sc[s]=chapter('cs%d'%(len(sc)+1),'sent',s)
        c=sc[s]
    add('s','sent',c,t,day=n if daily else 0,ko=t,zh=zh,say=t,why=why,scene=s,ex=ex,ez=ez)
chapter('cm1','song','喜欢的歌')
for _,p in rows('songs.txt'):
    i,ar,ti,ly,tg,tz,zh,why=p; add('m','song','cm1',ar+ti+ly,fixed=i,ko=ly,zh=zh,say=ly,artist=ar,title=ti,tg=tg,tz=tz,why=why,ex=ly,ez=zh)
(C/'ids.json').write_text(json.dumps(lock,ensure_ascii=False,indent=0))
ids=[c['id'] for c in cards]; assert len(ids)==len(set(ids))
for c in cards:
    if c['mod']=='gram': assert len(set(c['op']))==len(c['op']),c['ko']
    if c['mod']=='rule': assert c['pron'] not in c['bad'],c['ko']
# every text the page can speak
texts={}
def t(x):
    x=ko.clean(x)
    if x: texts[ko.key(x)]=x
for c in cards:
    for f in ('say','ex','w','tg'):
        if c.get(f):
            t(c[f]); [t(x) for x in ko.tokens(c[f])]
    if c['mod']=='kana': t(c['zh']); 
    if c['mod']=='gram': t(c['q'].replace('___',c['op'][0]))
assert len(texts)==len(set(texts.values()))
(ROOT/'tools'/'texts.json').write_text(json.dumps(texts,ensure_ascii=False,indent=0))
videos=json.loads((C/'videos.json').read_text())
def build(v):
    cfg=json.loads((v/'config.json').read_text());o=OUT/cfg['id'];o.mkdir(parents=True,exist_ok=True)
    cs=[c for c in cards if c['mod']!='song' or c['id'] in cfg['songs']]
    shutil.copytree(v/'mascots',o/'m',dirs_exist_ok=True)
    for f in ('icon-180.png','icon-512.png'): shutil.copy(v/f,o/f)
    data={'cfg':cfg,'cards':cs,'chs':chs,'rules':rules,'videos':videos}
    js=(ROOT/'src/app.js').read_text()+(ROOT/'src/game.js').read_text()
    for lang,fn in (('hans',lambda s:s),('hant',hant)):
        (o/f'app.{lang}.js').write_text('const DATA='+fn(json.dumps(data,ensure_ascii=False,separators=(',',':')))+';\n'+fn(js))
    shutil.copy(ROOT/'src/app.css',o/'app.css')
    for f in ('fonts','art'): shutil.copytree(ROOT/'src'/f,o/f,dirs_exist_ok=True)
    h=hashlib.sha1(b''.join((o/f).read_bytes() for f in ('app.hans.js','app.hant.js','app.css'))+b''.join(p.read_bytes() for d in ('m','art','fonts') for p in sorted((o/d).iterdir()))).hexdigest()[:10]
    # pictures and fonts keep their file names, so the version goes in the address: phones hold on to old copies otherwise
    (o/'app.css').write_text(re.sub(r'url\(((?:art|fonts)/[^)?]+)\)',rf'url(\1?v={h})',(o/'app.css').read_text()))
    main=cfg['mascots'][cfg['main']]
    for s,d in (('index.html','index.html'),('sw.js','sw.js')):
        (o/d).write_text((ROOT/'src'/s).read_text().replace('{{V}}',h).replace('{{ID}}',cfg['id']).replace('{{NAME}}',hant(cfg['name'])).replace('{{MAIN}}',main['img']).replace('{{COLOR}}',cfg['color']))
    (o/'manifest.webmanifest').write_text(json.dumps({'name':hant(cfg['name']),'short_name':hant(cfg['name']),'start_url':'./','scope':'./','id':'./','display':'standalone','background_color':cfg['color'],'theme_color':cfg['color'],'icons':[{'src':'icon-512.png','sizes':'512x512','type':'image/png'},{'src':'icon-180.png','sizes':'180x180','type':'image/png'}]},ensure_ascii=False))
    return cfg['id']
if '--texts' not in sys.argv:
    vs=[build(v) for v in sorted((ROOT/'versions').iterdir()) if (v/'config.json').exists()]
    (OUT/'index.html').write_text('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=exo/"><title>→</title><a href="exo/">→</a>')
    (OUT/'.nojekyll').write_text('')
    miss=[x for k,x in texts.items() if not (OUT/'audio'/(k+'.mp3')).exists()]
    print('versions',vs,'missing audio',len(miss),miss[:5])
from collections import Counter
print(Counter(c['mod'] for c in cards),'texts',len(texts))
