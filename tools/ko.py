"""Standard pronunciation of one eojeol (no spaces), romanisation, and the shared audio key."""
import re, unicodedata
L='ㄱ ㄲ ㄴ ㄷ ㄸ ㄹ ㅁ ㅂ ㅃ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ'.split()
V='ㅏ ㅐ ㅑ ㅒ ㅓ ㅔ ㅕ ㅖ ㅗ ㅘ ㅙ ㅚ ㅛ ㅜ ㅝ ㅞ ㅟ ㅠ ㅡ ㅢ ㅣ'.split()
T=[''] + 'ㄱ ㄲ ㄳ ㄴ ㄵ ㄶ ㄷ ㄹ ㄺ ㄻ ㄼ ㄽ ㄾ ㄿ ㅀ ㅁ ㅂ ㅄ ㅅ ㅆ ㅇ ㅈ ㅊ ㅋ ㅌ ㅍ ㅎ'.split()
def dec(c):
    n=ord(c)-0xAC00
    return [L[n//588],V[n%588//28],T[n%28]]
def comp(l,v,t): return chr(0xAC00+L.index(l)*588+V.index(v)*28+T.index(t))
REP={'ㄲ':'ㄱ','ㅋ':'ㄱ','ㄳ':'ㄱ','ㄺ':'ㄱ','ㄵ':'ㄴ','ㄶ':'ㄴ','ㅅ':'ㄷ','ㅆ':'ㄷ','ㅈ':'ㄷ','ㅊ':'ㄷ','ㅌ':'ㄷ','ㅎ':'ㄷ','ㄼ':'ㄹ','ㄽ':'ㄹ','ㄾ':'ㄹ','ㅀ':'ㄹ','ㄻ':'ㅁ','ㅍ':'ㅂ','ㅄ':'ㅂ','ㄿ':'ㅂ'}
SPLIT={'ㄳ':('ㄱ','ㅆ'),'ㄵ':('ㄴ','ㅈ'),'ㄺ':('ㄹ','ㄱ'),'ㄻ':('ㄹ','ㅁ'),'ㄼ':('ㄹ','ㅂ'),'ㄽ':('ㄹ','ㅆ'),'ㄾ':('ㄹ','ㅌ'),'ㄿ':('ㄹ','ㅍ'),'ㅄ':('ㅂ','ㅆ')}
ASP={'ㄱ':'ㅋ','ㄷ':'ㅌ','ㅂ':'ㅍ','ㅈ':'ㅊ'}
TEN={'ㄱ':'ㄲ','ㄷ':'ㄸ','ㅂ':'ㅃ','ㅅ':'ㅆ','ㅈ':'ㅉ'}
NAS={'ㄱ':'ㅇ','ㄷ':'ㄴ','ㅂ':'ㅁ'}
# whole-stem facts the letter rules cannot know (tensing in compounds and after -(으)ㄹ, ㄴ-insertion)
FIX=[(r'여권',"여꿘"),(r'인기',"인끼"),(r'할게',"할께"),(r'갈게',"갈께"),(r'낼게',"낼께"),(r'볼게',"볼께"),(r'릴게',"릴께"),(r'낼게',"낼께"),(r'문할게',"문할께"),(r'명할게',"명할께"),(r'문법',"문뻡"),(r'서울역',"서울력"),(r'지하철역',"지하철력"),(r'안경을',"안경을"),(r'일곱',"일곱"),(r'가격',"가격"),(r'눈사람',"눈싸람"),(r'강가',"강까"),(r'날씨',"날씨"),(r'한자',"한짜"),(r'앉고',"안꼬"),(r'무슨',"무슨"),(r'계란',"계란")]
def say(w):
    for a,b in FIX: w=w.replace(a,b)
    s=[dec(c) if '가'<=c<='힣' else c for c in w]
    n=len(s)
    for i in range(n):
        if isinstance(s[i],str): continue
        l,v,t=s[i]
        if v=='ㅢ' and l!='ㅇ': s[i][1]='ㅣ'
        nx=s[i+1] if i+1<n and not isinstance(s[i+1],str) else None
        if not t: continue
        if not nx: s[i][2]=REP.get(t,t); continue
        nl,nv=nx[0],nx[1]
        if nl=='ㅇ':
            if t in('ㅎ',): s[i][2]=''
            elif t=='ㄶ': s[i][2]='';nx[0]='ㄴ'
            elif t=='ㅀ': s[i][2]='';nx[0]='ㄹ'
            elif t=='ㅇ': pass
            elif t in('ㄷ','ㅌ') and nv=='ㅣ': s[i][2]='';nx[0]={'ㄷ':'ㅈ','ㅌ':'ㅊ'}[t]
            elif t=='ㄾ' and nv=='ㅣ': s[i][2]='ㄹ';nx[0]='ㅊ'
            elif t in SPLIT: s[i][2],nx[0]=SPLIT[t]
            else: s[i][2]='';nx[0]=t
            continue
        if t in('ㅎ','ㄶ','ㅀ'):
            keep={'ㅎ':'','ㄶ':'ㄴ','ㅀ':'ㄹ'}[t]
            if nl in ASP and nl!='ㅂ': s[i][2]=keep;nx[0]=ASP[nl];continue
            if nl=='ㅅ': s[i][2]=keep;nx[0]='ㅆ';continue
            if nl=='ㄴ': s[i][2]=keep or 'ㄴ'; t=s[i][2]
            else: s[i][2]=t=REP[t]
        if nl=='ㅎ':
            r=REP.get(t,t)
            if t in SPLIT and SPLIT[t][1] in ASP: s[i][2]=SPLIT[t][0];nx[0]=ASP[SPLIT[t][1]];continue
            if t=='ㅈ': s[i][2]='';nx[0]='ㅊ';continue
            if r in ASP:
                s[i][2]='';nx[0]='ㅊ' if (t=='ㄷ' and nv in('ㅣ','ㅕ')) else ASP[r];continue
            s[i][2]=r;continue
        if t=='ㄺ' and nl=='ㄱ': s[i][2]='ㄹ';nx[0]='ㄲ';continue
        r=REP.get(t,t)
        if r in('ㄱ','ㄷ','ㅂ'):
            if nl in TEN: nx[0]=TEN[nl]
            elif nl in('ㄴ','ㅁ'): r=NAS[r]
            elif nl=='ㄹ': r=NAS[r];nx[0]='ㄴ'
        elif r in('ㅁ','ㅇ') and nl=='ㄹ': nx[0]='ㄴ'
        elif r=='ㄴ' and nl=='ㄹ': r='ㄹ'
        elif r=='ㄹ' and nl=='ㄴ': nx[0]='ㄹ'
        if t in('ㄵ','ㄻ','ㄼ','ㄾ') and nl in TEN: nx[0]=TEN[nl]
        s[i][2]=r
    return ''.join(comp(*x) if isinstance(x,list) else x for x in s)
RL=dict(zip(L,'g kk n d tt r m b pp s ss _ j jj ch k t p h'.split()));RL['ㅇ']=''
RV=dict(zip(V,'a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i'.split()))
RT={'':'','ㄱ':'k','ㄴ':'n','ㄷ':'t','ㄹ':'l','ㅁ':'m','ㅂ':'p','ㅇ':'ng'}
def rom(p):
    out='';prev=''
    for c in p:
        if not('가'<=c<='힣'): out+=c;prev='';continue
        l,v,t=dec(c);a=RL[l]
        if l=='ㄹ' and prev=='ㄹ': a='l'
        out+=a+RV[v]+RT.get(t,'');prev=t
    return out
def clean(t):
    t=unicodedata.normalize('NFC',t).replace('…',' ')
    return re.sub(r'\s+',' ',re.sub(r'[()"“”/\-]',' ',t)).strip()
def key(t):
    """cyrb53, same as audioKey() in app.js"""
    m=0xffffffff;h1,h2=0xdeadbeef,0x41c6ce57
    for ch in clean(t):
        c=ord(ch);h1=((h1^c)*2654435761)&m;h2=((h2^c)*1597334677)&m
    h1=(((h1^(h1>>16))*2246822507)&m)^(((h2^(h2>>13))*3266489909)&m)
    h2=(((h2^(h2>>16))*2246822507)&m)^(((h1^(h1>>13))*3266489909)&m)
    return format(4294967296*(2097151&h2)+h1,'014x')
def tokens(s): return [re.sub(r'[^가-힣]','',x) for x in s.split() if re.search('[가-힣]',x)]
