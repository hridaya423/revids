"""Copy rendered Blender sequences into the HyperFrames project."""
from pathlib import Path
import shutil, sys
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
design=root/'blender/studio/output'
selected=sys.argv[1:]
def camera(name,take,a,z):
    if selected and name not in selected:return
    dest=assets/'print'/name
    dest.mkdir(exist_ok=True,parents=True)
    for f in range(a,z+1):
        src=design/take/f'{f:04d}.jpg'
        assert src.stat().st_size>50000,src
        shutil.copyfile(src,dest/src.name)
camera('tweezers','pick-final',96,146)
camera('link','link-final',427,484)
camera('check','check-final',221,238)
camera('m27','last-final',1480,1514)
camera('m04','winding-final',1098,1118)
camera('m08','aid-final',1164,1185)
camera('m25','wafer-final',1449,1469)
camera('hole','fluid-final',790,823)
camera('firstlight','led-final',842,870)

camera('bank','bank-final',770,794)
if not selected or 'stamp' in selected:
    from PIL import Image
    take=design/'stamp-final'
    target=assets/'print/stamp'
    target.mkdir(exist_ok=True)
    for frame in range(1502,1515):
        image=Image.open(take/f'{frame:04d}.png')
        out=Image.new('RGBA',image.size,(0,0,0,0))
        bbox=image.getbbox()
        out.paste(image.crop(bbox),bbox)
        out.save(target/f'{frame:04d}.png',compress_level=6)
if not selected or 'bank' in selected:
    from PIL import Image
    masks=assets/'print/caps-matte'
    masks.mkdir(exist_ok=True)
    for frame in range(772,793):
        src=design/'bank-final/caps'/f'{frame:04d}.png'
        mask=Image.open(src).getchannel('A')
        channel=Image.new('LA',mask.size,0)
        channel.putalpha(mask)
        channel.save(masks/src.name,compress_level=6)
