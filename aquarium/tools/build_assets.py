"""Compile generated photographic plates to baseline JPEG and transparent GIF89a.

Only technical preparation: crop, align, resize, mirror, color-key and encode.
No animals are drawn by this script. The black background is the asset color key.
"""
from collections import deque
import json
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = {
    'clown': ('clown', 52, 34, 230),
    'clown_small': ('clown', 32, 22, 260),
    'yellow': ('yellow', 60, 46, 290),
    'blue': ('blue', 50, 30, 220),
    'school': ('blue', 57, 25, 270),
    'jelly': ('jelly', 34, 60, 470),
    'jelly_small': ('jelly', 25, 44, 520),
    'shark': ('shark', 132, 48, 340),
}


def keyed(tile):
    """Flood the black border so black eyes/markings stay part of the animal."""
    tile = tile.convert('RGB')
    w,h = tile.size
    pixels = tile.load()
    visited = bytearray(w*h)
    queue = deque()
    for x in range(w):
        queue.append((x,0)); queue.append((x,h-1))
    for y in range(h):
        queue.append((0,y)); queue.append((w-1,y))
    while queue:
        x,y = queue.popleft()
        index = y*w+x
        if visited[index] or max(pixels[x,y]) > 3:
            continue
        visited[index] = 1
        for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny*w+nx]:
                queue.append((nx,ny))
    if sum(visited) < w*h*0.35:
        raise ValueError('Expected a pure black background, not a printed checkerboard')
    result = tile.convert('RGBA')
    result.putalpha(Image.frombytes('L',(w,h),bytes(0 if v else 255 for v in visited)))
    return result


def source_frames(name):
    with Image.open(ROOT / f'artwork/{name}-key.png') as source:
        if source.width != source.height or source.width % 2:
            raise ValueError('Sprite sheets must be even-sized squares')
        cell = source.width//2
        return [keyed(source.crop((i%2*cell,i//2*cell,(i%2+1)*cell,(i//2+1)*cell)))
                for i in range(4)]


def fit_frames(source, size, jelly=False):
    crops = [frame.crop(frame.getbbox()) for frame in source]
    scale = min((size[0]-4)/max(f.width for f in crops),
                (size[1]-4)/max(f.height for f in crops))
    result = []
    for frame in crops:
        frame = frame.resize((max(1,round(frame.width*scale)),max(1,round(frame.height*scale))),
                             Image.Resampling.LANCZOS)
        out = Image.new('RGBA',size)
        x = (size[0]-frame.width)//2
        y = 2 if jelly else (size[1]-frame.height)//2
        out.alpha_composite(frame,(x,y))
        result.append(out)
    return result


def gif(frames, destination, duration):
    # Reserve palette index 255 for GIF's binary transparency. A single palette
    # prevents fin colors flickering between poses. All frames restore to clear.
    sample = Image.new('RGB',(frames[0].width*len(frames),frames[0].height))
    for i,frame in enumerate(frames):
        sample.paste(frame.convert('RGB'),(i*frame.width,0))
    palette = sample.quantize(colors=160,dither=Image.Dither.NONE)
    encoded = []
    for frame in frames:
        indexed = frame.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE)
        alpha = frame.getchannel('A')
        indexed.paste(255,(0,0),alpha.point(lambda value: 255 if value < 100 else 0))
        indexed.info['transparency'] = 255
        encoded.append(indexed)
    # Forward and back gives the four-pose cycle a soft return to its first pose.
    order = [encoded[i] for i in (0,1,2,3,2,1)]
    order[0].save(destination,save_all=True,append_images=order[1:],loop=0,
                  duration=duration,transparency=255,background=255,
                  disposal=2,optimize=False)


def build():
    dest = ROOT / 'artwork/compiled/assets'
    dest.mkdir(exist_ok=True,parents=True)
    with Image.open(ROOT / 'artwork/background.png') as source:
        source.resize((320,240),Image.Resampling.LANCZOS).convert('RGB').save(
            dest / 'ocean.jpg',quality=91,subsampling=0,progressive=False,optimize=True)
    sources = {name:source_frames(name) for name in ('clown','blue','yellow','jelly','shark')}
    report = {}
    for name,(source,w,h,duration) in VARIANTS.items():
        if name=='school':
            small = fit_frames(sources[source],(17,11))
            frames=[]
            for phase in range(4):
                group=Image.new('RGBA',(w,h))
                for i in range(3):
                    group.alpha_composite(small[(phase+i)%4],(20*i,7*i))
                frames.append(group)
        else:
            frames = fit_frames(sources[source],(w,h),source=='jelly')
        directions = ('r',) if source=='jelly' else ('r','l')
        for direction in directions:
            oriented = frames if direction=='r' else [ImageOps.mirror(frame) for frame in frames]
            filename = f'{name}_{direction}.gif'
            gif(oriented,dest / filename,duration)
            report[filename] = {'bytes':(dest / filename).stat().st_size,'width':w,'height':h,
                                'poses':4,'cycle_ms':duration*6}
    (ROOT / 'artwork/build-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'Prepared {len(report)} GIF assets; {sum(v["bytes"] for v in report.values()):,} bytes')


if __name__ == '__main__':
    build()
