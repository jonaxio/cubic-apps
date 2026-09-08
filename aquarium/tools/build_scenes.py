"""Bake photographic residents into two seamless 32-second native GIF scenes.

One GIF decoder on the device; all compositing happens at build time. Fish cross
the frame without turning on screen. Both scenes share the same periodic motion
and join at the same background/resident pose; the shark enters/exits offscreen.
"""
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FRAME_MS, FRAMES = 100, 320


def load(name):
    frames=[]
    with Image.open(ROOT / 'artwork/compiled/assets' / name) as gif:
        for i in range(gif.n_frames):
            gif.seek(i); frames.append(gif.convert('RGBA'))
    return frames


def render(index, shark=False):
    phase=index/FRAMES
    out=BACKGROUND.copy()
    # Distant shark behind the residents, visible in seconds 6..26 only.
    if shark and 60<=index<260:
        progress=(index-60)/200
        paste(out,'shark_r',-150+620*progress,88+math.sin(progress*math.tau)*5,index,164,14)
    for name,x,y,offset,opa in [('jelly_r',61,70,0,126),('jelly_small_r',264,100,2.6,108)]:
        paste(out,name,x+math.sin(phase*math.tau+offset)*9,
              y+math.sin(phase*math.tau*2+offset)*6,index,opa,11)
    for name,initial,y,direction,opa,cycles in [
        ('clown_l',214,131,-1,245,23),('yellow_r',91,161,1,232,18),
        ('blue_r',168,178,1,224,24),('clown_small_r',139,92,1,216,21),
        ('school_l',241,69,-1,132,20),
    ]:
        width=SPRITES[name][0].width
        margin=width/2+12; span=320+2*margin
        x=(initial+margin+direction*phase*span)%span-margin
        wave=math.sin(phase*math.tau*2+y)*4
        paste(out,name,x,y+wave,index,opa,cycles)
    return out.convert('RGB')


def paste(out,name,x,y,index,opacity,cycles):
    frames=SPRITES[name]
    frame=frames[(index*cycles*len(frames)//FRAMES)%len(frames)].copy()
    frame.putalpha(frame.getchannel('A').point(lambda a:round(a*opacity/255)))
    out.alpha_composite(frame,(round(x-frame.width/2),round(y-frame.height/2)))


def save_gif(frames,path,palette):
    encoded=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    encoded[0].save(path,save_all=True,append_images=encoded[1:],duration=FRAME_MS,
                    loop=0,optimize=True,disposal=1)


def build():
    global BACKGROUND,SPRITES
    BACKGROUND=Image.open(ROOT / 'artwork/compiled/assets/ocean.jpg').convert('RGBA')
    names=('shark_r','jelly_r','jelly_small_r','clown_l','yellow_r','blue_r','clown_small_r','school_l')
    SPRITES={name:load(name+'.gif') for name in names}
    clips={name:[render(i,name=='shark') for i in range(FRAMES)] for name in ('reef','shark')}
    sample=Image.new('RGB',(320*32,240))
    for scene,name in enumerate(('reef','shark')):
        for i in range(16):sample.paste(clips[name][i*20],((scene*16+i)*320,0))
    palette=sample.quantize(colors=256,dither=Image.Dither.NONE)
    for name,frames in clips.items():
        save_gif(frames,ROOT / 'package/assets' / (name+'.gif'),palette)
        print(name,FRAMES,'frames;', (ROOT / 'package/assets' / (name+'.gif')).stat().st_size,'bytes')
    render(0).save(ROOT / 'package/assets/poster.jpg',quality=91,subsampling=0,progressive=False,optimize=True)


if __name__=='__main__':build()
