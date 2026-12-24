"""Second pass for clips the checker was unsure of: many takes, judged on the clip repeated three times (single syllables
are too short for the recogniser alone)."""
import json,re,sys,numpy as np,soundfile as sf,tts,ko
from concurrent.futures import ThreadPoolExecutor
A=tts.A;P=tts.ROOT/'tools/audio_check.json';D=json.load(open(P));X=json.load(open(tts.ROOT/'tools/texts.json'))
syl={ko.clean(l.split('|')[4]) for l in open(tts.ROOT/'content/kana.txt') if l[0]!='#'}
todo=[(k,v[0]) for k,v in D.items() if not re.search(r'\d',v[2]) and (v[1]>.12 or v[0] in syl)]
def judge(R,y,r,t):
    n=len(ko.tokens(t));reps=3 if len(re.sub('[^가-힣]','',t))<=3 else 1
    gap=np.zeros(int(r*.28),'f4');z=np.concatenate(sum([[y,gap] for _ in range(reps)],[]));c,h=tts.score(R,z,r,' '.join([t]*reps));return c,h
def work(L):
    T,R=tts.tts(),tts.asr();o=[]
    for k,t in L:
        base=re.sub('[.?!]$','',t);end=t[-1] if t[-1] in '.?!' else '.';forms=[base+end,base+'!',base+'~.',base] if len(base)<=2 else [base+end]
        best=None
        for n in range(24 if len(base)<=2 else 12):
            y,r=tts.take(T,forms[n%len(forms)],tts.SID,(1.0,.9,.8,.95,.85,1.05)[n//len(forms)%6],10)
            if y is None or len(y)/r>(1.3 if len(base)==1 else 99): continue
            c,h=judge(R,y,r,t)
            if best is None or c<best[0]: best=(c,h,y,r)
            if c==0: break
        if best: sf.write(A/(k+'.mp3'),best[2],best[3],format='MP3',bitrate_mode='VARIABLE',compression_level=.75);o.append((k,t,round(best[0],2),best[1]))
    return o
with ThreadPoolExecutor(4) as p: res=[x for r in p.map(work,[todo[i::4] for i in range(4)]) for x in r]
for k,t,c,h in res: D[k]=[t,c,h]
json.dump(D,open(P,'w'),ensure_ascii=False,indent=0)
b=sorted([x for x in res if x[2]>.05],key=lambda x:-x[2]);print(len(res),'still unsure',len(b));print(' | '.join(f'{t}~{h}:{c}' for _,t,c,h in b))
