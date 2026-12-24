"""Turn a flat picture into a gouache-and-pencil painting, stroke by stroke. Same input, same painting."""
import cv2, numpy as np
def paint(rgba, sizes=(34,18,9,5), seed=1, line=None, line_w=5, hatch=1.0, jitter=1.0, detail=26, fur=False):
    """rgba: uint8 HxWx4. sizes: brush widths, wide to fine. fur: strokes hang down like plush.
    line: BGR-free (r,g,b) pencil colour of the outline, or None. Returns uint8 rgba."""
    r=np.random.default_rng(seed);H,W=rgba.shape[:2];a=rgba[...,3]
    solid=(a>127).astype('u1');src=rgba[...,:3].copy()
    # spread the colours past the edge, so that strokes on the rim don't pick up the backdrop
    if a.min()<255: src=cv2.inpaint(cv2.resize(src,(W//4,H//4)),1-cv2.resize(solid,(W//4,H//4),interpolation=0),5,cv2.INPAINT_TELEA);src=cv2.resize(src,(W,H),interpolation=cv2.INTER_CUBIC);src[solid>0]=rgba[...,:3][solid>0]
    for _ in range(3): src=cv2.bilateralFilter(src,9,26,9)
    can=cv2.GaussianBlur(src,(0,0),sizes[0]);cov=np.zeros((H,W),'u1')
    g=cv2.cvtColor(src,cv2.COLOR_RGB2GRAY).astype('f4')
    for n,b in enumerate(sizes):
        ref=cv2.GaussianBlur(src,(0,0),b*.45);gb=cv2.GaussianBlur(g,(0,0),b*.8)
        gx=cv2.Sobel(gb,5,1,0);gy=cv2.Sobel(gb,5,0,1);mag=np.hypot(gx,gy)
        diff=np.abs(can.astype('i2')-ref.astype('i2')).sum(2);step=max(3,int(b*.62))
        P=[(x,y) for y in range(0,H,step) for x in range(0,W,step)];r.shuffle(P)
        for x,y in P:
            x=int(np.clip(x+r.integers(-step,step+1),0,W-1));y=int(np.clip(y+r.integers(-step,step+1),0,H-1))
            if not solid[y,x] or (n>0 and diff[y,x]<detail*(1 if n<2 else 1.5 if n<3 else 2.2) and r.random()>(.10,.10,.05,0)[min(n,3)]): continue
            c=ref[y,x].astype('f4');c=c+r.normal(0,5.5*jitter)+r.normal(0,3*jitter,3);c=np.clip(c,0,255)
            t=np.arctan2(gx[y,x],-gy[y,x]) if mag[y,x]>3 else (np.pi/2 if fur else .35)
            if fur and mag[y,x]<14: t=np.pi/2+(x/W-.5)*1.1
            t+=r.normal(0,.22);L=b*r.uniform(1.6,3.2) if n<3 else b*r.uniform(1.3,2.4)
            bend=r.normal(0,.35);k=np.linspace(-.5,.5,7);ang=t+bend*k
            px=x+np.cumsum(np.cos(ang))*L/7-np.cos(t)*L/2;py=y+np.cumsum(np.sin(ang))*L/7-np.sin(t)*L/2
            nx,ny=-np.sin(t),np.cos(t);m=max(3,b//4)
            # one stroke is a bundle of bristles with slightly different colour
            for q in range(m):
                o=(q/(m-1)-.5)*b*.8;cc=np.clip(c+r.normal(0,4.5*jitter),0,255);j=r.uniform(0,L*.12)
                pts=np.stack([px+nx*o+np.cos(t)*j,py+ny*o+np.sin(t)*j],1)
                cv2.polylines(can,[np.round(pts*8).astype('i4')],False,cc.tolist(),max(1,int(b/m*1.5)),cv2.LINE_AA,3)
    out=can.astype('f4')
    # coloured-pencil grain: dry pigment catches the tooth of the paper
    tooth=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),1.5);tooth/=tooth.std()
    out+=tooth[...,None]*1.7*hatch
    if fur: out=hairs(out,cv2.GaussianBlur(src,(0,0),6),solid,r)
    al=a.astype('f4')/255
    if a.min()<255:
        # an uneven, hand-cut edge
        wob=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),9);wob/=wob.std()
        d=cv2.distanceTransform(solid,cv2.DIST_L2,5)-cv2.distanceTransform(1-solid,cv2.DIST_L2,5)-4
        al=np.clip((d+wob*1.8)/2+.5,0,1)
        if line is not None:
            w=line_w*(1+.38*np.clip(wob,-1.6,1.6));e=np.clip(1-np.abs(d+wob*1.8-line_w*.35)/w*1.05,0,1)**.6
            e*=np.clip(.93+tooth*.22,.25,1);out=out*(1-e[...,None]*.92)+np.array(line,'f4')*e[...,None]*.92
    return np.dstack([np.clip(out,0,255),al*255]).astype('u1')
def hairs(out,ref,solid,r):
    """short pencil ticks over the paint, darker where the form turns away"""
    H,W=solid.shape;im=np.clip(out,0,255).astype('u1').copy();d=cv2.distanceTransform(solid,cv2.DIST_L2,5);g=cv2.cvtColor(ref,cv2.COLOR_RGB2GRAY).astype('f4');sh=cv2.GaussianBlur(g,(0,0),40)-g
    e=np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(0,0),4),5));cx=W/2
    for _ in range(H*W//900):
        x,y=int(r.integers(0,W)),int(r.integers(0,H))
        if not solid[y,x] or d[y,x]<14 or e[y,x]>1.6: continue
        dark=r.random()<np.clip(.42+sh[y,x]/45+max(0,60-d[y,x])/130,.15,.95);c=ref[y,x].astype('f4');c=c*np.array([.91,.85,.83]) if dark else c+(255-c)*.45
        L=r.uniform(18,38);t=np.pi/2+(x-cx)/W*1.5+r.normal(0,.22);b=r.normal(0,.3);k=np.linspace(0,1,5);ang=t+b*k
        p=np.stack([x+np.cumsum(np.cos(ang))*L/5,y+np.cumsum(np.sin(ang))*L/5],1);cv2.polylines(im,[np.round(p*8).astype('i4')],False,c.tolist(),2,cv2.LINE_AA,3)
    return cv2.addWeighted(im.astype('f4'),.72,out.astype('f4'),.28,0)
