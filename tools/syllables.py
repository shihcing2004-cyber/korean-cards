"""Single syllables the voice blurs on its own are cut out of a carrier word, at the silent closure of the next consonant."""
import json,numpy as np,soundfile as sf,tts,ko
from concurrent.futures import ThreadPoolExecutor
CUT={'의':['의자','의복','의처','의표'],'타':['타코','타파','타카'],'카':['카페','카타','카파'],'우':['우표','우체국','우크'],'애':['애처','애타','애플'],'워':['워크','워터','워프'],'파':['파카','파타'],'외':['외투','외치','외출'],'얘':['얘처럼','얘까지','얘크'],'두':['두표','두컵','두통'],'것':None}
P=tts.ROOT/'tools/audio_check.json';D=json.load(open(P))
def one(it):
    s,W=it
    if not W: return
    T,R=tts.tts(),tts.asr();best=None
    for w in W:
        for sp in(.62,.7,.78,.86):
            y,r=tts.take(T,w+'.',tts.SID,sp,12)
            if y is None: continue
            e=np.convolve(y**2,np.ones(int(.008*r))/int(.008*r),'same')**.5;v=np.where(e>e.max()*.45)[0][0];lo=np.where(e[v:]<e.max()*.07)[0]
            if not len(lo) or lo[0]<.12*r: continue
            z=y[:v+lo[0]+int(.01*r)].copy();f=min(len(z)//3,int(.05*r));z[-f:]*=np.linspace(1,0,f);z=np.concatenate([z,np.zeros(int(.1*r),'f4')]);z*=min(.12/np.sqrt((z[abs(z)>.01]**2).mean()),.95/abs(z).max())
            g=np.zeros(int(.28*r),'f4');c,h=tts.score(R,np.concatenate([z,g]*3),r,' '.join([s]*3));c-=min(.35,len(z)/r)*.1
            if best is None or c<best[0]: best=(c,h,z,r,w,sp)
    return s,best
for x in ThreadPoolExecutor(4).map(one,CUT.items()):
    if not x or not x[1]: print(x and x[0],'none');continue
    s,(c,h,z,r,w,sp)=x;k=ko.key(s);old=D[k][1];use=c+.035<old;print(s,w,sp,round(c,2),h,'old',old,D[k][2],round(len(z)/r,2),'USE' if use else '')
    if use:
        sf.write(tts.A/(k+'.mp3'),z,r,format='MP3',bitrate_mode='VARIABLE',compression_level=.75);D[k]=[s,round(c+.035,2),h+' (cut '+w+')']
        if s=='의' : sf.write(tts.A/(ko.key('의.')+'.mp3'),z,r,format='MP3',bitrate_mode='VARIABLE',compression_level=.75)
json.dump(D,open(P,'w'),ensure_ascii=False,indent=0)
