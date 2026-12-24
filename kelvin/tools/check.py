"""Check the encoded movie, including every audio packet, and compare requested frames to independent captures."""
import argparse
from pathlib import Path
import cv2
import hashlib
import json
import numpy as np
import subprocess
from contact import frames,decoded

def probe(file,*args):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json',*args,file]))

def audio(file):
    packets=probe(file,'-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,size,data_hash,side_data_list','-show_data_hash','sha256')['packets']
    digest=subprocess.check_output(['ffmpeg','-v','error','-i',file,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip().split('=')[1]
    return packets,digest

def check(inputs):
    original,film=inputs.original,inputs.film
    streams=probe(film,'-show_streams')['streams']
    assert len(streams)==2
    picture,sound=streams
    take=lambda s,keys:{k:s[k] for k in keys.split()}
    report={'file':film.name,'picture':take(picture,'width height pix_fmt codec_name color_range color_space color_transfer color_primaries start_time duration avg_frame_rate nb_frames'),
            'sound':take(sound,'codec_name sample_rate channels time_base start_time duration nb_frames')}
    assert (picture['width'],picture['height'],picture['avg_frame_rate'],int(picture['nb_frames']))==(1920,1080,'25/1',1800)
    assert all(float(s['start_time'])==0 and float(s['duration'])==72 for s in streams)
    assert all(picture[k]=='bt709' for k in ['color_space','color_transfer','color_primaries'])
    pts=sorted(int(p['pts']) for p in probe(film,'-select_streams','v:0','-show_packets','-show_entries','packet=pts')['packets'])
    num,den=map(int,picture['time_base'].split('/'))
    assert len(pts)==1800 and all(p*num*25==i*den for i,p in enumerate(pts))
    assert sound['time_base']=='1/48000' and sound['channels']==2
    packets,digest=audio(film)
    src,ref_digest=audio(original)
    assert packets==src and digest==ref_digest=='3fd0d62e8f2d4dc94e275660fe5f520565aa71291aa5613096f94112972a258c'
    report.update(audio_packets_identical=len(src),audio_sha256=digest,video_pts_exact=len(pts))
    print('Audio',len(packets),'packets with matching timestamps and payloads. Video',len(pts),'frames on time.',flush=True)
    stamps=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',film,'-map','0:v:0','-f','framehash','-hash','sha256','-']).decode()
    keys=[row.rsplit(',',1)[-1].strip() for row in stamps.splitlines() if row and not row.startswith('#')]
    assert len(keys)==1800
    repeated=[i for i in range(1,len(keys)) if keys[i]==keys[i-1]]
    notes=[]; dark=[]; anchors={}; means=[]; reference=None
    n=0; delta=[]; last=None
    for pix in decoded(film,640,360):
        small=cv2.resize(pix,(320,180),interpolation=cv2.INTER_AREA)
        grey=cv2.cvtColor(small,cv2.COLOR_RGB2GRAY)
        level=float(grey.mean())
        means.append(level)
        if level<10 or grey.std()<2: dark.append([n,round(level,2),round(float(grey.std()),2)])
        if last is not None: delta.append(round(float(cv2.absdiff(small,last).mean()),3))
        last=small
        if inputs.checks:
            path=inputs.checks/f'{n:04d}.png'
            if not path.exists():path=path.with_suffix('.jpg')
            if path.exists():
                ref=cv2.cvtColor(cv2.imread(str(path)),cv2.COLOR_BGR2RGB)
                r=cv2.resize(ref,(320,180),interpolation=cv2.INTER_AREA)
                err=cv2.absdiff(small,r)
                anchors[n]=round(float(err.mean()),3)
        if n in (55,80,1740,1799):
            binary=(grey<117).astype(np.uint8)
            if reference is None:reference=binary
            iou=(binary&reference).sum()/(binary|reference).sum()
            if iou<.99:notes.append(['brand',n,round(float(iou),4)])
        n+=1
    report.update(decoded=n,duplicates=repeated,dark=dark,min_luma=round(min(means),2),max_luma=round(max(means),2),notes=notes)
    if inputs.checks:
        assert set(frames('story'))<=set(anchors),'Missing verification stills'
        if inputs.every:assert len(anchors)==1800
        report.update(anchors=anchors,comparison_mean=round(float(np.mean(list(anchors.values()))),3))
        print('Largest differences against independent frames',sorted(anchors.items(),key=lambda q:-q[1])[:12])
    print('Decode',n,'duplicates',repeated[:25],'dark or flat',dark[:12],'notes',notes)
    shots=json.loads((Path(__file__).resolve().parents[1]/'design/original.json').read_text())
    for s in shots:
        name=s['name']; a=s['a']; b=s['b']
        movement=delta[a:b]
        print(f"{name:<12}{a:4}-{b:4}   {min(movement):5.2f}  {np.mean(movement):5.2f}  {max(movement):5.2f}  at {a+1+int(np.argmax(movement)):4}")
    report.update(delta=delta,sha256=hashlib.file_digest(film.open('rb'),'sha256').hexdigest())
    inputs.output.write_text(json.dumps(report,indent=2)+'\n')
    assert n==1800 and not repeated and not notes
    assert all(202<=i<=223 and (std>2 or i==202) and level>4 for i,level,std in dark),dark
    assert max(anchors.values(),default=0)<6 and report.get('comparison_mean',0)<3, 'Inspect mismatched stills'

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('film',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--checks',type=Path)
    p.add_argument('--every',action='store_true')
    p.add_argument('--original',type=Path,default=Path(__file__).resolve().parents[1]/'assets/kelvin.m4a')
    check(p.parse_args())
