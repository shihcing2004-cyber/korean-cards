import onnxruntime as ort, numpy as np
from PIL import Image, ImageFilter
from collections import deque
S=ort.InferenceSession('isnet.onnx',providers=['CPUExecutionProvider']);n=S.get_inputs()[0].name
src=Image.open('original.jpeg').convert('RGB')
TH={'suho':250.5,'chan':249,'kai':205,'sehun':243,'do':245}
B={'suho':(270,580,470,850),'chan':(155,1930,325,2145),'do':(180,2390,315,2543),'kai':(170,2780,325,2980),'sehun':(180,3215,320,3405)}
sheet=Image.new('RGB',(1500,1000),'#5b8f7a');x=0
for k,b in B.items():
    c=src.crop(b);p=30;q=Image.new('RGB',(c.width+2*p,c.height+2*p),'white');q.paste(c,(p,p))
    s=max(q.size);sq=Image.new('RGB',(s,s),'white');sq.paste(q,((s-q.width)//2,(s-q.height)//2))
    a=np.asarray(sq.resize((1024,1024),3)).astype('f4')/255-.5
    m=S.run(None,{n:a.transpose(2,0,1)[None].astype('f4')})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    big=sq.resize((s*4,s*4),3).filter(ImageFilter.UnsharpMask(2,60,2))
    # the background is pure white: true alpha where the pixel is not white, inside the network mask
    al=np.asarray(Image.fromarray((m*255).astype('u1')).resize(big.size,3)).astype('f4')/255
    al=np.clip((al-.35)/.45,0,1)
    from scipy import ndimage as nd
    lo=nd.gaussian_filter(np.asarray(sq.resize(big.size,3)).min(2).astype('f4'),2.0)
    fg=lo<TH.get(k,247)
    fg=nd.binary_closing(fg,iterations=4);fg=nd.binary_fill_holes(fg)
    lab,c_=nd.label(fg);sz=nd.sum(fg,lab,range(1,c_+1));fg=lab==1+int(np.argmax(sz))
    fg=nd.binary_opening(fg,iterations=3);fg=nd.binary_erosion(fg,iterations={'sehun':5,'kai':3,'do':4,'chan':3}.get(k,2))
    al=np.clip(nd.gaussian_filter(fg.astype('f4'),1.6)*1.0,0,1)
    rgb=np.asarray(big).astype('f4')/255
    # remove white fringe: un-mix white on partial edge pixels
    e=np.clip(al,.05,1)[...,None];rgb=np.where(al[...,None]<.99,np.clip((rgb-(1-e))/e,0,1)*.6+rgb*.4,rgb)
    o=Image.fromarray((np.dstack([rgb,al])*255).astype('u1'),'RGBA');o=o.crop(o.getchannel('A').point(lambda v:255*(v>20)).getbbox())
    o.thumbnail((560,560),3);o.save(f'build/{k}.png');o.save(f'build/{k}.webp',quality=86);print(k,o.size)
    t=o.copy();t.thumbnail((290,460));sheet.paste(t,(x,20),t);t2=o.copy();t2.thumbnail((290,460));y=Image.new('RGB',(300,490),'#ffe9a8');sheet.paste(y,(x,500));sheet.paste(t2,(x,510),t2);x+=300
sheet.save('sheet.png')
