"""Paint the five dolls from their cut-outs. Usage: mascots.py <cut-outs dir> <out dir>"""
import sys,cv2,numpy as np,pathlib
from PIL import Image
from paint import paint
LINE={'sehun':(122,82,32),'suho':(116,92,128),'chan':(150,62,84),'do':(150,62,96),'kai':(48,24,18)}
src,out=map(pathlib.Path,sys.argv[1:3])
for k,l in LINE.items():
    im=Image.open(src/f'{k}.webp').convert('RGBA');im=im.resize((im.width*2,im.height*2),3)
    p=Image.new('RGBA',(im.width+40,im.height+40));p.paste(im,(20,20))
    a=np.asarray(p).copy();x=a[...,:3].astype('f4')
    # deeper shadows and richer colour than the photo, as a painter would mix them
    m=cv2.GaussianBlur(x,(0,0),30);x=x+(x-m)*.55;g=x.mean(2,keepdims=True);x=g+(x-g)*1.38;a[...,:3]=np.clip(x,0,255)
    o=Image.fromarray(paint(a,seed=7,line=l,sizes=(44,24,13,6),line_w=9,fur=True));o.resize((o.width//2,o.height//2),3).save(out/f'{k}.webp',quality=88);print(k,o.size)
