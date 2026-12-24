"""Official drawings + one winter item each, drawn on top. The characters themselves stay as they are (only reflections in the product photo are tidied)."""
import asyncio, base64, io, cv2, numpy as np
from PIL import Image
from playwright.async_api import async_playwright
INK='#5f3138';PAD=110
def st(d,c=INK,w=9,f='none'): return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def scarf(cx,y,w,c,dk,side):
    h=50;l,r=cx-w/2,cx+w/2;s=side;kx=cx+s*w*.27;ty=y+34
    tail=f'M{kx-22*s} {ty}C{kx-20*s} {ty+45} {kx-14*s} {ty+75} {kx-10*s} {ty+104}L{kx+40*s} {ty+92}C{kx+36*s} {ty+60} {kx+30*s} {ty+28} {kx+24*s} {ty-4}z'
    fr=''.join(st(f'M{kx+(-8+i*11.5)*s} {ty+101-i*2.8}l{2*s} 17',c,7)+st(f'M{kx+(-8+i*11.5)*s} {ty+103-i*2.8}l{2*s} 15',INK,2.5) for i in range(5))
    band=f'M{l} {y}C{l-18} {y+14} {l-14} {y+40} {l+8} {y+h-6}Q{cx} {y+h+30} {r-8} {y+h-6}C{r+14} {y+40} {r+18} {y+14} {r} {y}Q{cx} {y+30} {l} {y}z'
    knit=''.join(st(f'M{l+w*t} {y+10+52*t*(1-t)}q{6 if t>.5 else -6} 14 0 {24+6*t}',dk,3.5) for t in(.1,.22,.34,.46,.58,.7,.82,.92))
    return fr+st(tail,f=c)+st(f'M{kx-14*s} {ty+66}l{46*s} -11M{kx-12*s} {ty+82}l{48*s} -11',dk,6)+st(band,f=c)+knit+st(f'M{kx-30*s} {y+16}C{kx-36*s} {y+44} {kx-26*s} {y+66} {kx-4*s} {y+66}C{kx+26*s} {y+66} {kx+32*s} {y+44} {kx+26*s} {y+14}Q{kx} {y+22} {kx-30*s} {y+16}z',f=c)+st(f'M{kx-10*s} {y+30}q-4 14 2 26M{kx+9*s} {y+29}q3 14 -2 26',dk,3.5)
def hat(cx,y,w,h,c,dk,cuff,cd,pom=True,rot=0):
    l,r=cx-w/2,cx+w/2;o=f'<g transform="rotate({rot} {cx} {y})">'
    if pom: o+=st(f'M{cx-34} {y-h-6}q-10-22 10-28 6-20 26-12 22-8 26 14 18 12 4 28 2 18-18 18-14 14-28 2-18 0-20-22z',f=cuff)+st(f'M{cx-12} {y-h-20}q6-8 14-6M{cx+6} {y-h+2}q8 0 12-8',cd,4)
    o+=st(f'M{l+12} {y}C{l+6} {y-h*.75} {cx-w*.26} {y-h} {cx} {y-h}S{r-6} {y-h*.75} {r-12} {y}z',f=c)
    o+=''.join(st(f'M{cx+t*w*.86} {y-8}Q{cx+t*w*.8} {y-h*.6} {cx+t*w*.36} {y-h*(.93-abs(t)*.5)}',dk,4) for t in(-.36,-.18,0,.18,.36))
    f=lambda x:y-18+26*(1-((x-cx)/(w/2))**2)
    o+=st(f'M{l-4} {y-20}Q{cx} {y+18} {r+4} {y-20}Q{r+16} {y+8} {r+2} {y+30}Q{cx} {y+74} {l-2} {y+30}Q{l-16} {y+8} {l-4} {y-20}z',f=cuff)
    o+=''.join(st(f'M{x} {f(x)-2}v32',cd,4) for x in np.linspace(l+18,r-18,9))
    return o+'</g>'
def mitten(x,y,s,c,dk,rot=0): return f'<g transform="translate({x} {y}) rotate({rot}) scale({s} 1)">'+st('M-27-22C-40 6-36 44-4 48 26 50 36 26 30 6 44 6 48-12 36-20 28-26 24-18 22-14L20-26z',f=c)+st('M-14 8v20M0 8v24M14 10v18',dk,4)+st('M-33-34Q-4-46 25-36L28-14Q-2-24-32-10z',f='#fff8ea')+'</g>'
Y='#efe85c';P='#fb84a9';PK='#fccbd2'
SPEC={
 'sehun':dict(fix=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{Y}"/>' for x,y,a,b in((413,236,14,12),(420,262,12,11),(395,291,14,13),(20,212,14,26)))+st('M14 160Q4 212 12 262',w=10)+st('M438 232Q436 262 424 288',w=9)+st('M282 362Q334 352 374 334',w=9),
   on=scarf(224,338,250,'#e4574f','#b93a3c',1)),
 'suho':dict(fix=st('M8 330Q22 372 62 404',w=9)+st('M386 326Q370 372 330 404Q300 424 258 431',w=9)+'<path d="M62 470L112 500 120 552 104 548 96 512 74 506z" fill="#efeef0"/>'+st('M98 432Q62 450 55 478Q60 506 88 510Q104 506 110 486',w=9)+st('M104 506Q97 545 101 575',w=9)+st('M276 434Q316 452 319 490Q312 512 288 512',w=9),
   on=scarf(192,402,232,'#78aee6','#4d83c2',-1)),
 'chan':dict(erase='M526 262L496 330 462 362 470 400 560 380 560 262zM49 214L49 300 66 300 52 250z',fix=st('M498 280L476 326 450 350',P,16)+st('M518 262Q506 308 482 333T456 356',w=10)+st('M58 206Q54 252 74 300',w=10),
   on=mitten(150,424,1,'#79b98c','#4f9268',14)+mitten(440,424,-1,'#79b98c','#4f9268',-14)),
 'do':dict(fix=st('M74 212Q50 262 31 330',PK,16)+st('M503 218Q518 262 524 335',PK,14)+st('M66 206Q38 256 14 340',w=10)+st('M514 206Q534 262 538 340',w=10),
   on=hat(272,118,300,92,'#8cb9ea','#5f8fcb','#fff8ea','#d9c9ae',False,-3),leaf=(225,0,302,80,-30)),
 'kai':dict(erase='M40 400L62 400 78 428 104 440 104 456 40 456zM100 512L124 520 122 548 130 566 100 566z',fix=st('M62 396Q70 424 100 432',c='#26161a',w=9)+st('M130 520Q120 544 138 562',c='#26161a',w=9),
   on=hat(250,74,262,104,'#c9434f','#98303d','#fff2d6','#d8bd8e'))}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
        for k,s in SPEC.items():
            im=Image.open(f'official/a_{k}.png').convert('RGBA');w,h=im.size;u=base64.b64encode(open(f'official/a_{k}.png','rb').read()).decode();W,H=w+60,h+PAD+40
            lf='' 
            if 'leaf' in s:
                x0,y0,x1,y1,dy=s['leaf'];B=io.BytesIO();im.crop((x0,y0,x1,y1)).save(B,'PNG');lf=f'<image href="data:image/png;base64,{base64.b64encode(B.getvalue()).decode()}" x="{x0-6}" y="{y0+dy}"/>'
            g=await b.new_page(viewport={'width':W,'height':H})
            await g.set_content(f'<style>body{{margin:0;background:transparent}}</style><svg width="{W}" height="{H}" viewBox="-30 {-PAD} {W} {H}"><mask id="m" maskUnits="userSpaceOnUse" x="-30" y="-{PAD}" width="{W}" height="{H}"><rect x="-30" y="-{PAD}" width="{W}" height="{H}" fill="#fff"/><path d="{s.get("erase","M0 0")}" fill="#000"/></mask><image mask="url(#m)" href="data:image/png;base64,{u}"/>{s["fix"]}{"" if "leaf" in s else ""}{lf}{s["on"]}</svg>')
            a=np.asarray(Image.open(io.BytesIO(await g.screenshot(omit_background=True))).convert('RGBA')).astype('f4')
            # cream sticker edge, so the dark outline reads on the night sky
            al=a[...,3]/255;d=cv2.distanceTransform((al<.5).astype('u1'),cv2.DIST_L2,5);e=np.clip(8.5-d,0,1);A=np.maximum(al,e);rgb=a[...,:3]*al[...,None]+np.array([255,250,238])*(1-al[...,None])
            o=Image.fromarray(np.dstack([np.clip(rgb,0,255),A*255]).astype('u1'));o=o.crop(o.getbbox());o.thumbnail((560,600),3);o.save(f'../../versions/exo/mascots/{k}.webp',quality=90);print(k,o.size);await g.close()
        await b.close()
asyncio.run(main())
