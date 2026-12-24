"""Record every text in tools/texts.json with ONE Korean female voice (Supertonic 2, sid from argv) into docs/audio/.
Each clip is checked with a Korean speech recogniser; short clips get several takes and the best is kept."""
import json, sys, glob, pathlib, numpy as np, soundfile as sf, sherpa_onnx as s, re, os
from concurrent.futures import ThreadPoolExecutor
ROOT=pathlib.Path(__file__).resolve().parent.parent;A=ROOT/'docs/audio';A.mkdir(parents=True,exist_ok=True)
D=os.environ.get('TTS_DIR',str(pathlib.Path.home()/'tts/dl'))
d=glob.glob(D+'/sherpa-onnx-supertonic*/')[0];k=glob.glob(D+'/sherpa-onnx-zipformer-korean*/')[0];sv=glob.glob(D+'/sherpa-onnx-sense-voice*/')[0]
SID=int(os.environ.get('SID','3'))
def tts(): return s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=d+'duration_predictor.int8.onnx',text_encoder=d+'text_encoder.int8.onnx',vector_estimator=d+'vector_estimator.int8.onnx',vocoder=d+'vocoder.int8.onnx',tts_json=d+'tts.json',unicode_indexer=d+'unicode_indexer.bin',voice_style=d+'voice.bin'),num_threads=1)))
def asr(): return s.OfflineRecognizer.from_sense_voice(model=sv+'model.int8.onnx',tokens=sv+'tokens.txt',language='ko',use_itn=False,num_threads=1)
def jamo(t):
    import ko;o=''
    for w in ko.tokens(t):
        for c in ko.say(w): o+=''.join(ko.dec(c))
    return o
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=[i+1]
        for j,y in enumerate(b): q.append(min(p[j+1]+1,q[j]+1,p[j]+(x!=y)))
        p=q
    return p[-1]
def take(T,text,sid,speed,steps):
    g=s.GenerationConfig();g.sid=sid;g.num_steps=steps;g.speed=speed;g.extra={'lang':'ko'}
    x=T.generate(text,g);y=np.array(x.samples,'f4');r=x.sample_rate
    e=np.convolve(y**2,np.ones(441)/441,'same')**.5;on=np.where(e>max(.012,e.max()*.03))[0]
    if len(on)<800: return None,r
    a,b=max(0,on[0]-int(.05*r)),min(len(y),on[-1]+int(.12*r));y=y[a:b].copy();f=int(.02*r);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f)
    rms=np.sqrt((y[y**2>1e-4]**2).mean());y*=min(.12/rms,.95/abs(y).max());return y,r
def score(R,y,r,text):
    st=R.create_stream();st.accept_waveform(r,np.concatenate([np.zeros(r//4,'f4'),y,np.zeros(r//4,'f4')]));R.decode_stream(st)
    h=re.sub('<[^>]*>','',st.result.text);a,b=jamo(text),jamo(h);return lev(a,b)/max(1,len(a)),h
def work(items):
    T,R=tts(),asr();out=[]
    for key,text in items:
        say=text if re.search('[.?!]$',text) else text+'.';best=None
        for n in range(8):
            y,r=take(T,say,SID,(1.0,.95,.9,1.05,.85,.92,.98,.88)[n],8 if n<3 else 12)
            if y is None: continue
            c,h=score(R,y,r,text)
            if best is None or c<best[0]: best=(c,h,y,r)
            if c<=.08 or (n>=5 and c<.25): break
        sf.write(A/(key+'.mp3'),best[2],best[3],format='MP3',bitrate_mode='VARIABLE',compression_level=.75);out.append((key,text,round(best[0],2),best[1]))
    return out
if __name__=='__main__':
    X=json.load(open(ROOT/'tools/texts.json'));todo=[(k,v) for k,v in X.items() if '--all' in sys.argv or not (A/(k+'.mp3')).exists()]
    if '--n' in sys.argv: todo=todo[::max(1,len(todo)//int(sys.argv[-1]))]
    with ThreadPoolExecutor(4) as p: res=[x for r in p.map(work,[todo[i::4] for i in range(4)]) for x in r]
    L=ROOT/'tools/audio_check.json';old=json.load(open(L)) if L.exists() else {}
    old.update({k:[t,c,h] for k,t,c,h in res});old={k:v for k,v in old.items() if k in X};json.dump(old,open(L,'w'),ensure_ascii=False,indent=0)
    print(len(res),'mean',np.mean([x[2] for x in res]),'bad',sum(x[2]>.25 for x in res))
