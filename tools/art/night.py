"""Draw the night-sky art: skies with EXO logos as constellations, sticker props, balloons, logo and power emblem masks.
Run inside tools/art: python3 night.py <folder with the downloaded logos> (names as in LOGO and POWER)"""
import asyncio,base64,io,math,random,sys,pathlib,cv2,numpy as np
from PIL import Image
from playwright.async_api import async_playwright
SRC=pathlib.Path(sys.argv[1]);OUT=pathlib.Path('../../src/art');INK='#4a2b45'
LOGO=['l2012','l2013','l2013b','l2014','l2015','l2016','l2017','l2018','l2018b','l2019'];POWER=['sehun','suho','chan','do','kai']
R=random.Random(12)
def mask(k):
    im=Image.open(SRC/k).convert('RGBA');im.thumbnail((1400,1400),3);a=np.asarray(im).astype('f4');lum=a[...,:3].mean(2)/255;al=a[...,3]/255
    m={'l2012':lum*al,'l2015':(1-lum)*al,'l2018':np.clip(lum*1.5,0,1)*al,'l2018b':np.clip(lum*1.25+.12,0,1)*al,'l2019':1-lum}.get(k,al)
    if k=='l2012': m=m[:int(m.shape[0]*.66)]
    if k=='l2016': m=cv2.dilate(m.astype('f4'),np.ones((5,5)))
    m=np.where(m<.06,0,m);o=np.dstack([np.full(m.shape+(3,),255.),m*255]).astype('u1');o=Image.fromarray(o);o=o.crop(o.getchannel('A').point(lambda v:255*(v>24)).getbbox());s=max(o.size);q=Image.new('RGBA',(s,s),(255,255,255,0));q.paste(o,((s-o.width)//2,(s-o.height)//2));q.thumbnail((400,400),3);return q
def uri(im): b=io.BytesIO();im.save(b,'PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def st(d,c=INK,w=8,f='none'): return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
G='<path d="{}" fill="{}"/>'
hexa=lambda x,y,r:'M'+'L'.join(f'{x+r*math.cos(math.radians(60*i)):.0f} {y+r*math.sin(math.radians(60*i)):.0f}' for i in range(6))+'z'
exo=lambda x,y,r,c,w:st(f'M{x-r*.95} {y}h{r*.62}M{x-r*.48} {y-r*.83}L{x+r*.48} {y+r*.83}M{x+r*.48} {y-r*.83}L{x-r*.48} {y+r*.83}',c,w)
P={}
P['stick']=(240,420,st('M92 220h56l-8 170q-20 14-40 0z',f='#fff8ea')+st('M100 300h40M102 330h36','#d9c9ae',6)+st('M80 200h80l-10 30h-60z',f='#c8cfe8')+st(hexa(120,112,96),f='#ffe08a')+st(hexa(120,112,70),'#fff6cf',7)+exo(120,112,70,'#c98a1c',9))
P['gift']=(300,290,st('M44 118h212v140q0 14-14 14H58q-14 0-14-14z',f='#d9465a')+st('M30 84h240v44H30z',f='#ee6474')+f'<path d="M130 84h40v188h-40z" fill="#ffd98f"/>'+st('M130 84v188M170 84v188')+st('M150 82C90 92 60 26 98 18s52 34 52 64zc60 10 90-56 52-64s-52 34-52 64z',f='#ffd98f'))
P['snowman']=(300,360,st('M150 172a92 90 0 1 0 1 0z',f='#f7f9ff')+st('M150 48a68 66 0 1 0 1 0z',f='#f7f9ff')+st('M74 168q76 40 152 0l8 26q-84 44-168 0z',f='#5f97dd')+st('M190 196l22 66 30-10-22-64z',f='#5f97dd')+''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="{INK}"/>' for x,y in((126,104),(176,104),(150,232),(150,268)))+st('M148 118l40 10-38 10z',f='#f39a3e',w=6)+st('M98 62h104v-14H98zM114 48V6h72v42z',f='#46315c'))
P['pine']=(300,400,st('M132 330h36v52h-36z',f='#8a5a45')+st('M150 170l118 170H32z',f='#3f9079')+st('M150 96l96 144H54z',f='#4aa288')+st('M150 26l72 116H78z',f='#58b398')+''.join(st(d,'#fff',13) for d in('M112 86l38-60 38 60','M88 190l22-36','M212 190l-22-36','M70 286l24-36','M230 286l-24-36'))+''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}"/>' for x,y,c in((130,130,'#ffd98f'),(170,120,'#ff97a8'),(118,212,'#9cd0ff'),(182,220,'#ffd98f'),(150,186,'#ff97a8'),(90,316,'#ffd98f'),(150,300,'#9cd0ff'),(210,316,'#ff97a8')))+st('M150 4l8 16 18 2-13 12 3 18-16-9-16 9 3-18-13-12 18-2z',f='#ffd25e',w=6))
P['planet']=(380,280,st('M190 40a100 100 0 1 0 1 0z',f='#8f7fe0')+'<path d="M96 116q94 34 188-6M92 160q96 34 196-6" stroke="#b7abf2" stroke-width="14" fill="none" stroke-linecap="round"/>'+'<circle cx="232" cy="84" r="13" fill="#7465c9"/><circle cx="146" cy="208" r="11" fill="#7465c9"/>'+st('M98 98C20 116 4 156 40 172 110 200 280 150 344 100 384 60 340 48 276 72',INK,30)+st('M98 98C20 116 4 156 40 172 110 200 280 150 344 100 384 60 340 48 276 72','#ffd98f',15))
P['house']=(340,340,st('M60 150h220v160H60z',f='#f2c7a0')+st('M36 160L170 36l134 124z',f='#b9475c')+st('M24 164q8-22 30-30L170 26l116 108q22 8 30 30-24 12-44-6-22 18-46 0-28 18-56 0-28 18-56 0-24 18-46 0-20 18-44 6z',f='#f7f9ff')+st('M146 310v-74q24-26 48 0v74z',f='#8a5a45')+st('M84 206h38v38H84zM218 206h38v38h-38z',f='#ffe08a'))
P['lamp']=(200,420,st('M88 150h24v230H88z',f='#5b659f')+st('M66 380h68v24H66z',f='#5b659f')+st('M58 150l14-88h56l14 88z',f='#ffe08a')+st('M44 62h112L128 26H72z',f='#5b659f')+st('M44 58q14-14 28-4 12-28 28-28t28 28q14-10 28 4','#f7f9ff',14))
P['tree']=(420,440,st('M190 420q24-90-6-170M232 420q-20-90 10-176M210 420V230M196 330q-60-20-96-70M226 330q60-20 100-70M206 270q-30-50-60-80M216 270q30-50 60-80','#d9c4ff',15)+''.join(f'<circle cx="{x}" cy="{y}" r="{r+14}" fill="#ffd98f" opacity=".22"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x,y,r,c in((96,250,26,'#ffd98f'),(330,250,26,'#ffd98f'),(140,180,30,'#ffb3c4'),(282,180,30,'#a9d6ff'),(210,120,34,'#ffe9b8'),(170,100,20,'#c9b5ff'),(254,100,20,'#b8ecd2'),(66,206,17,'#a9d6ff'),(360,206,17,'#ffb3c4'),(210,60,18,'#ffd98f'),(110,130,16,'#b8ecd2'),(318,130,16,'#c9b5ff'))))
P['corn']=(220,280,st('M110 14c56 28 72 104 56 180-10 46-102 46-112 0C38 118 54 42 110 14z',f='#ffd25e')+st('M74 70q36 14 72 0M62 112q48 14 96 0M62 154q48 14 96 0M110 26v180M86 40v160M134 40v160','#dd9a24',5)+st('M110 268C40 250 16 184 26 120c36 26 70 70 84 148zc70-18 94-84 84-148-36 26-70 70-84 148z',f='#66b27f'))
P['star']=(260,260,st('M130 22l32 68 74 10-54 52 13 74-65-36-65 36 13-74-54-52 74-10z',f='#ffd25e',w=10)+st('M96 104q18-6 28-26','#fff6cf',10))
P['book']=(320,290,st('M160 70Q110 30 26 44v186q84-14 134 26 50-40 134-26V44Q210 30 160 70z',f='#8f7fe0')+st('M160 78Q116 46 48 54v152q68-8 112 26 44-34 112-26V54Q204 46 160 78zM160 78v154',f='#fffaf0')+st('M76 92q28-2 54 12M76 128q28-2 54 12M190 104q26-14 54-12','#c9b5ff',9)+st('M206 150l14 14 28-32','#f3ab45',11))
P['moon']=(280,280,st('M176 24A118 118 0 1 0 256 176 96 96 0 0 1 176 24z',f='#ffd98f')+f'<circle cx="104" cy="160" r="11" fill="#f0b95c"/><circle cx="140" cy="206" r="8" fill="#f0b95c"/>'+st('M214 70l9 20 22 3-16 15 4 22-19-11-19 11 4-22-16-15 22-3z',f='#fff6cf',w=7))
BC={'red':('#ffb9c4','#e85d78'),'gold':('#ffe8b0','#f3ab45'),'green':('#d6f3d6','#6fbf8a'),'blue':('#cfe6ff','#659fe6'),'pink':('#ffd3ea','#e57fb8'),'lilac':('#e4d8ff','#9a83e6')}
def bal(c,W=300,H=372):
    a,b=BC[c];d='M150 318C46 250 26 180 26 138 26 62 80 22 150 22s124 40 124 116c0 42-20 112-124 180z'
    return f'<defs><radialGradient id="g" cx=".5" cy=".58" r=".62"><stop offset="0" stop-color="{a}"/><stop offset=".55" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient><filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="13"/></filter></defs><path d="{d}" fill="{b}" opacity=".55" filter="url(#b)"/><path d="{d}" fill="url(#g)"/><path d="M150 316l-14 20h28z" fill="{b}"/><path d="M62 112q10-40 46-52" stroke="#fff" stroke-width="10" stroke-linecap="round" fill="none" opacity=".85"/>'
DEF='<defs><radialGradient id="gl"><stop offset="0" stop-color="#ffd27a" stop-opacity=".62"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient><filter id="n" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="46"/></filter><filter id="lg" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
def stars(w,h,n,y0=0):
    o=''.join(f'<circle cx="{R.uniform(0,w):.0f}" cy="{R.uniform(y0,h):.0f}" r="{R.choice([.8,.8,1.1,1.1,1.6,2.1])}" fill="{R.choice(["#fff","#fff","#ffe9b8","#cfe0ff"])}" opacity="{R.uniform(.35,.95):.2f}"/>' for _ in range(n))
    for _ in range(n//22):
        x,y,s=R.uniform(20,w-20),R.uniform(y0,h),R.uniform(5,9);o+=f'<path d="M{x} {y-s}Q{x} {y} {x+s} {y} {x} {y} {x} {y+s} {x} {y} {x-s} {y} {x} {y} {x} {y-s}z" fill="#fff6d8"/>'
    return o
neb=lambda x,y,a,b,c,o,r=0:f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" opacity="{o}" filter="url(#n)" transform="rotate({r} {x} {y})"/>'
snow=lambda w,y,a,c:f'<path d="M0 {y}C{w*.18} {y-a} {w*.36} {y-a*.7} {w*.52} {y-a*.2}S{w*.84} {y-a*1.1} {w} {y-a*.4}V4000H0z" fill="{c}"/>'
def lights(w,y,sag,n):
    f=lambda x:y+4*sag*(x/w)*(1-x/w);o=f'<path d="M-5 {y}Q{w/2} {y+2*sag} {w+5} {y}" stroke="#5b659f" stroke-width="2.500" fill="none"/>'
    for i in range(n):
        x=(i+.5)*w/n;yy=f(x)+10;o+=f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="22" fill="url(#gl)"/><path d="M{x-4} {yy-10:.0f}h8v6h-8z" fill="#6b75b0"/><circle cx="{x:.0f}" cy="{yy:.0f}" r="6.500" fill="#fff0c4"/>'
    return o
N1,N2='#141937','#27306a'
def con(M,k,x,y,s,o=.5,r=0): return f'<image href="{M[k]}" x="{x-s/2}" y="{y-s/2}" width="{s}" height="{s}" opacity="{o}" transform="rotate({r} {x} {y})" filter="url(#lg)"/>'
def skies(M):
    base=lambda w,h,a=N1,b=N2:DEF+f'<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient><rect width="{w}" height="{h}" fill="url(#k)"/>'
    w,h=560,2000;B={}
    B['bg']=(560,1212,DEF+f'<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{N1}"/><stop offset="1" stop-color="{N2}"/></linearGradient><rect width="560" height="1212" fill="url(#k)"/>'+neb(120,420,220,90,'#5a4bb0',.35,-20)+neb(470,860,200,90,'#2f6f9e',.3,-20)+stars(560,1212,190))
    B['r0']=(w,h,base(w,h)+neb(150,500,240,80,'#2f8f8c',.42,-18)+neb(420,820,240,70,'#3c6fb8',.4,-18)+neb(180,1240,230,80,'#4b4aa8',.45,-18)+stars(w,1700,240)+snow(w,1700,90,'#33407e')+snow(w,1810,80,'#5265a8')+snow(w,1910,50,'#dfe7fb'))
    B['r1']=(w,h,base(w,h,N1,'#33286e')+neb(140,420,250,110,'#8a4bb0',.5,-24)+neb(430,900,250,110,'#5a4fd0',.5,-24)+neb(160,1400,250,110,'#a04b8a',.42,-24)+stars(w,h,300)+f'<circle cx="470" cy="640" r="92" fill="#7768cf"/><path d="M388 600q80 34 168-10M380 648q90 34 180-8" stroke="#9c8fe6" stroke-width="13" fill="none"/><ellipse cx="470" cy="640" rx="158" ry="30" fill="none" stroke="#ffd98f" stroke-width="8" opacity=".85" transform="rotate(-16 470 640)" stroke-dasharray="395 220" stroke-dashoffset="-12"/><circle cx="90" cy="1090" r="46" fill="#d98a9a"/><circle cx="74" cy="1076" r="9" fill="#c06f84"/><circle cx="104" cy="1104" r="7" fill="#c06f84"/>')
    city=''.join(f'<path d="M{x} {y}h{q}v900h-{q}z" fill="{c}"/><path d="M{x-4} {y+4}q{q/2} -16 {q+8} 0v-8q-{q/2}-14-{q+8} 0z" fill="#e6ecfc"/>'+''.join(f'<rect x="{x+14+i*26}" y="{y+30+j*40}" width="13" height="19" rx="3" fill="#ffdf95" opacity="{R.choice([.95,.9,.25])}"/>' for i in range(int((q-20)//26)+0) for j in range(9)) for x,y,q,c in((-10,1560,110,'#2f3a78'),(96,1640,90,'#3a4688'),(182,1520,104,'#2b3570'),(282,1610,96,'#3a4688'),(374,1550,92,'#2f3a78'),(462,1630,110,'#3a4688')))
    B['r2']=(w,h,base(w,h,N1,'#24407a')+neb(400,380,240,90,'#2f7fae',.45,-20)+neb(140,900,240,90,'#7a4bb0',.35,-20)+stars(w,1700,240)+lights(w,1390,40,9)+city+snow(w,1880,34,'#dfe7fb')+f'<linearGradient id="e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{N1}" stop-opacity="0"/><stop offset="1" stop-color="{N1}"/></linearGradient><rect y="1850" width="{w}" height="152" fill="url(#e)"/>')
    ecl='<circle cx="280" cy="430" r="210" fill="url(#gl)"/><circle cx="280" cy="430" r="120" fill="#fff0c4"/><circle cx="288" cy="424" r="113" fill="#141937"/>'
    B['r3']=(w,h,base(w,h,N1,'#2f2a6c')+neb(130,820,260,120,'#b0568f',.42,-24)+neb(440,1180,260,120,'#5a4fd0',.5,-24)+stars(w,h,330)+ecl+con(M,'l2012',288,424,150,.95)+'<circle cx="280" cy="1690" r="225" fill="url(#gl)" opacity=".5"/><circle cx="280" cy="1690" r="170" fill="#5b4fb8"/><path d="M118 1640q160 60 324 0M112 1716q168 64 336 0M150 1796q130 46 262 0" stroke="#7a6fd6" stroke-width="15" fill="none" stroke-linecap="round"/><circle cx="220" cy="1590" r="18" fill="#4b40a0"/><circle cx="352" cy="1674" r="13" fill="#4b40a0"/>')
    B['field']=(560,1000,DEF+f'<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{N1}"/><stop offset="1" stop-color="{N2}"/></linearGradient><rect width="560" height="1000" fill="url(#k)"/>'+neb(140,460,240,80,'#5a4bb0',.35,-20)+neb(430,680,220,70,'#2f7f9e',.32,-20)+stars(560,860,170)+con(M,'l2012',280,430,250,.1)+lights(560,24,34,9)+snow(560,900,60,'#5265a8')+snow(560,955,40,'#dfe7fb'))
    B['room']=(720,560,DEF+f'<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{N1}"/><stop offset="1" stop-color="{N2}"/></linearGradient><rect width="720" height="560" fill="url(#k)"/>'+neb(180,240,260,80,'#7a4bb0',.4,-16)+neb(560,300,240,70,'#2f7f9e',.36,-16)+stars(720,440,170)+snow(720,470,46,'#5265a8')+snow(720,520,34,'#dfe7fb'))
    return B
def sticker(a,edge=9):
    a=a.astype('f4');al=a[...,3]/255;d=cv2.distanceTransform((al<.5).astype('u1'),cv2.DIST_L2,5);A=np.maximum(al,np.clip(edge-d,0,1));rgb=a[...,:3]*al[...,None]+np.array([255,250,238])*(1-al[...,None]);return Image.fromarray(np.dstack([rgb,A*255]).clip(0,255).astype('u1'))
async def main():
    M={}
    for k in LOGO: m=mask(k);m.save(OUT/f'{k}.webp',quality=80);M[k]=uri(m)
    for k in POWER: m=mask(k);m.thumbnail((300,300),3);m.save(OUT/f'e_{k}.webp',quality=80)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
        async def shot(w,h,s,k,tr=True,pad=0):
            g=await b.new_page(viewport={'width':w+2*pad,'height':h+2*pad},device_scale_factor=k);await g.set_content(f'<style>body{{margin:0;background:transparent}}</style><svg width="{w+2*pad}" height="{h+2*pad}" viewBox="{-pad} {-pad} {w+2*pad} {h+2*pad}">{s}</svg>');x=await g.screenshot(omit_background=tr);await g.close();return Image.open(io.BytesIO(x))
        for n,(w,h,s) in P.items():
            o=await shot(w,h,s,1,pad=14)
            if n!='tree': o=sticker(np.asarray(o.convert('RGBA')))
            o=o.crop(o.getbbox());o.thumbnail((260,300),3);o.save(OUT/f'{n}.webp',quality=88)
        for c in BC: o=await shot(300,372,bal(c),1);o.thumbnail((260,324),3);o.save(OUT/f'bal_{c}.webp',quality=84)
        for n,(w,h,s) in skies(M).items(): o=(await shot(w,h,s,1.5,False)).convert('RGB');o.save(OUT/f'{n}.webp',quality=70);print(n,o.size,(OUT/f'{n}.webp').stat().st_size)
        M['chick']=uri(Image.open('../../versions/exo/mascots/sehun.webp').convert('RGBA'))
        R.seed(3);o=(await shot(512,512,DEF+f'<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{N1}"/><stop offset="1" stop-color="#3a3f96"/></linearGradient><rect width="512" height="512" fill="url(#k)"/>'+stars(512,512,60)+con(M,'l2012',256,250,430,.34)+lights(512,14,34,6)+snow(512,456,26,'#dfe7fb')+f'<image href="{M["chick"]}" x="76" y="104" width="360" height="380"/>',1,False)).convert('RGB')
        for z in (512,180): o.resize((z,z),3).save(f'../../versions/exo/icon-{z}.png')
        await b.close()
if __name__=='__main__': OUT.mkdir(exist_ok=True);asyncio.run(main())
