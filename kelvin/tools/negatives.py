"""Develop the live-action plates. Frames are indexed by their original cut number."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import subprocess as sp
import sys, json, math

root=Path(__file__).resolve().parents[1]
out=root/'assets'/'print'
shots={v['name']:v for v in json.loads((root/'design/original.json').read_text())}
def extract(shot):
    name,key,start,take,cx,cy,scale=shot
    src=root/f'work/source/px{key}.mp4'
    info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames,duration,color_space','-of','json',src]))['streams'][0]
    w,h,fr=info['width'],info['height'],float(Fraction(info['r_frame_rate']))
    length=int(info['nb_frames'] if info.get('nb_frames','N/A')!='N/A' else float(info['duration'])*fr)
    k=min(w/16,h/9)/scale
    width,height=round(k*8)*2,round(k*4.5)*2
    x=max(0,min(w-width,round(cx*w-width/2)))
    y=max(0,min(h-height,round(cy*h-height/2)))
    assert width<=w and height<=h,(w,h,k)
    a,b=[shots[name][s] for s in ('a','b')]
    handles=3
    first=round(start*fr)-handles*take
    n=b-a+1+handles*2
    assert first>=0 and first+(n-1)*take<length,(name,first,n,take,length)
    dest=out/name
    dest.mkdir(exist_ok=True,parents=True)
    path=root/'work'/('print-'+name+'.json')
    stamp=json.dumps(shot)
    if path.is_file() and path.read_text()==stamp and len(list(dest.glob('*.jpg')))==n:return
    wide=2304 if width>=2304 else 1920
    vf=f"select='not(mod(n\\,{take}))',crop={width}:{height}:{x}:{y}:exact=1,scale={wide}:{wide*9//16}:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt601:out_range=full,format=yuvj444p"
    sp.run(['ffmpeg','-v','error','-threads','3','-ss',str(max(0,first-.125)/fr),'-i',src,'-map','0:v:0','-an','-vf',vf,'-threads','3','-frames:v',str(n),'-q:v','1','-fps_mode','passthrough','-start_number',str(a-handles),'-y',dest/'%04d.jpg'],check=True)
    assert (dest/f'{b+handles:04d}.jpg').exists(),name
    path.write_text(stamp)
    print(name,str(key),n,flush=True)

if __name__=='__main__':
    specs=json.loads((root/'design/photography.json').read_text())
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(extract,[s for s in specs if len(sys.argv)==1 or s[0] in sys.argv[1:]]))
