"""Read numbered stills or a film and make a contact sheet in edit order."""
import subprocess as sp
from pathlib import Path
import argparse, json, re
from PIL import Image, ImageDraw
import numpy as np

def frames(spec):
    if spec=='story':
        return [0,15,30,48,78,100,104,109,115,125,136,148,166,181,199,214,223,230,237,244,258,264,278,292,299,308,317,331,351,358,369,385,397,407,415,427,436,446,462,473,489,511,520,540,564,581,602,618,633,654,675,696,712,731,743,751,765,778,785,797,810,824,837,848,861,873,885,897,911,924,937,954,977,1003,1023,1035]+frames('montage')+[1511,1528,1546,1554,1561,1570,1581,1588,1597,1616,1631,1653,1678,1693,1710,1729,1756,1799]
    if spec in ('montage','cuts'):
        shots=json.loads((Path(__file__).resolve().parents[1]/'design/original.json').read_text())
        if spec=='cuts':
            return [f for s in shots[1:] for f in range(s['a']-2,s['a']+2)]
        return [(s['a']+s['b'])//2 for s in shots if 'label' in s]
    out=[]
    for part in spec.split(','):
        a,b,k=re.fullmatch(r'(\d+)(?:-(\d+))?(?:/(\d+))?',part).groups()
        out.extend(range(int(a),int(b or a)+1,int(k or 1)))
    return out

def decoded(src,w,h,stop=None):
    # OpenCV applies a 601 conversion even to our tagged 709 master.
    cmd=['ffmpeg','-nostdin','-v','error','-i',str(src),'-map','0:v:0','-an',
         '-vf',f'scale={w}:{h}:flags=area+accurate_rnd:out_range=full,format=rgb24']
    if stop: cmd+=['-frames:v',str(stop)]
    with sp.Popen([*cmd,'-f','rawvideo','pipe:1'],stdout=sp.PIPE) as v:
        while data:=v.stdout.read(w*h*3):
            yield np.frombuffer(data,np.uint8).reshape(h,w,3)
        if v.wait(): raise OSError(f'Failed to decode {src}')

def cards(src,ns,w,h,offset):
    if src.is_dir():
        for n in ns:
            path=src/f'{n:04d}.jpg'
            yield n,Image.open(path if path.exists() else path.with_suffix('.png')).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        return
    wanted=set(ns)
    ordered=sorted(wanted)==ns
    hold={}
    for i,pix in enumerate(decoded(src,w,h,max(ns)-offset+1)):
        n=i+offset
        if n in wanted:
            tile=Image.fromarray(pix)
            if ordered: yield n,tile
            else: hold[n]=tile
            wanted.remove(n)
    if wanted: raise EOFError((src,sorted(wanted)))
    if not ordered:
        for n in ns: yield n,hold[n]
def sheet(images,target,width,cols,rows):
    count=cols*rows
    h=round(width*9/16)
    for i,(n,img) in enumerate(images):
        if i%count==0:
            sheet=Image.new('RGB',(cols*width,rows*(h+14)),(16,16,16))
            d=ImageDraw.Draw(sheet)
        x=i%cols*width
        y=(i%count//cols)*(h+14)
        sheet.paste(img,(x,y))
        d.text((x+3,y+h),str(n),fill='#ddd')
        if (i+1)%count==0:
            sheet.save(str(target)+f'-{i//count:02d}.jpg',quality=93,subsampling=0)
    if (i+1)%count:
        sheet.crop((0,0,sheet.width,y+h+14)).save(str(target)+f'-{i//count:02d}.jpg',quality=93,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('spec',nargs='?',default='story')
    p.add_argument('--size',type=int,default=320)
    p.add_argument('--cols',type=int,default=4)
    p.add_argument('--rows',type=int,default=5)
    p.add_argument('--offset',type=int,default=0)
    args=p.parse_args()
    args.dest.parent.mkdir(exist_ok=True,parents=True)
    sheet(cards(args.source,frames(args.spec),args.size,round(args.size*9/16),args.offset),args.dest,args.size,args.cols,args.rows)
