"""Trace small line icons / glyph art to vector paths in source-frame pixels (x10)."""
import cv2,numpy as np
from skimage import measure
from track import C
from bots import enc,dp
L=np.array([.0722,.7152,.2126],np.float32)
def ico(f,roi,fg=None,bg=None,up=4,thr=.5,avg=()):
    x,y,w,h=roi;im=np.mean([C(g)[y:y+h,x:x+w] for g in(avg or (f,))],0)@L
    b=np.median(np.r_[im[0],im[-1]]) if bg is None else np.array(bg[::-1],np.float32)@L;e=(im.min() if b>128 or fg is None and abs(im.min()-b)>abs(im.max()-b) else im.max()) if fg is None else np.array(fg[::-1],np.float32)@L
    a=np.clip((im-b)/(e-b),0,1).astype(np.float32);a=cv2.resize(np.pad(a,1),None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC);o=[]
    a=np.pad(a,1)
    for c in measure.find_contours(a,thr):
        if len(c)<10: continue
        p=(c[:-1,::-1]-1+.5)/up-1+np.array([x,y]);o.append(dp(p,.06))
    return enc(o)
def path(f,roi,fill,**k): return f'<path transform="scale(.1)" fill="{fill}" fill-rule="evenodd" d="{ico(f,roi,**k)}"/>'
