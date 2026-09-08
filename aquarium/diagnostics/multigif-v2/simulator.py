"""Run shipping Lua against native image/GIF API doubles, then composite a preview.

The images, GIF frames, positions, layer order and opacity come from the device app.
Pillow is not an LVGL decoder or an ESP32 firmware emulator.
"""
import argparse
from functools import lru_cache
import json
import math
from pathlib import Path

from lupa import LuaRuntime
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=32)
def asset(path):
    frames, durations = [], []
    with Image.open(path) as source:
        for index in range(getattr(source, 'n_frames', 1)):
            source.seek(index)
            frames.append(source.convert('RGBA'))
            durations.append(source.info.get('duration', 1000))
    return frames, durations


class Simulator:
    def __init__(self, now=1000, missing=(), missing_files=(), decode_failure=None,
                 timer_ok=True, timer_void=False, write_ok=True, allocation_fail=None,
                 layout_delay_ms=0, gif_limit=None):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.objects = {}
        self.next_id = self.created = self.deleted = self.frames = self.source_sets = 0
        self.logs = []
        self.missing_files = set(missing_files)
        self.decode_failure = decode_failure
        self.layout_delay_ms = layout_delay_ms
        self.gif_limit = gif_limit
        self.allocation_fail = allocation_fail
        self.write_ok = write_ok
        g = self.lua.globals()
        g.capture = self.capture
        g.disk_exists = self.disk_exists
        g.write_log = self.write_log
        self.lua.execute('''
            now=1000; exiting=false; timer_ok=true; timer_void=false
            function millis() return now end
            app={exiting=function() return exiting end}
            key={handlers={}}
            sys={version=function() return 'desktop test double, not firmware' end}
            file={exists=function(path) return disk_exists(path) end,
                  putcontents=function(path,data) return write_log(path,data) end}
            tmr={ALARM_AUTO=1,timers={}}
            function tmr.create()
                if timer_create_fail then return nil end
                local t={active=false,age=0}
                function t:alarm(ms,mode,fn)
                    if not timer_ok then return false end
                    assert(mode==tmr.ALARM_AUTO)
                    self.active=true;self.ms=ms;self.fn=fn
                    if not timer_void then return true end
                end
                function t:unregister() self.active=false end
                table.insert(tmr.timers,t);return t
            end
            function advance(ms)
                now=(now+ms)%4294967296
                for _,t in ipairs(tmr.timers) do
                    if t.active then
                        t.age=t.age+ms
                        if t.age>=t.ms then t.age=t.age%t.ms;t.fn() end
                    end
                end
            end
            function lv_scr_act() return 0 end
            function lv_img_create(root) assert(root==0);return capture('create','image') end
            function lv_gif_create(root) assert(root==0);return capture('create','gif') end
            function lv_label_create(root) assert(root==0);return capture('create','label') end
            function lv_img_set_src(id,path) capture('source',id,path) end
            function lv_gif_set_src(id,path) capture('source',id,path) end
            function lv_label_set_text(id,text) capture('text',id,text) end
            function lv_obj_set_pos(id,x,y) capture('pos',id,x,y) end
            function lv_obj_set_size(id,w,h) capture('size',id,w,h) end
            function lv_obj_get_width(id) return capture('width',id) end
            function lv_obj_get_height(id) return capture('height',id) end
            function lv_obj_set_style_opa(id,opa,sel) assert(sel==0);capture('opa',id,opa) end
            function lv_obj_set_style_text_color(id,c,s) end
            function lv_obj_set_style_bg_color(id,c,s) end
            function lv_obj_set_style_bg_opa(id,c,s) end
            function lv_obj_del(id) capture('delete',id) end
        ''')
        g.now, g.timer_ok, g.timer_void = now, timer_ok, timer_void
        for name in missing:
            g[name] = None
        self.reload()

    def disk_exists(self, path):
        assert path.startswith('/sd/apps/aquarium/')
        relative = path.removeprefix('/sd/apps/aquarium/')
        return relative not in self.missing_files and (ROOT / 'package' / relative).is_file()

    def write_log(self, path, data):
        assert path == '/sd/apps/aquarium/startup.log'
        self.logs.append(data)
        return self.write_ok

    def reload(self):
        self.lua.execute((ROOT / 'package/main.lua').read_text())
        self.app = self.lua.globals().AQUARIUM_APP

    def advance(self, ms=50):
        self.lua.globals().advance(ms)
        self.frames += 1

    def capture(self, op, *args):
        if op == 'create':
            if self.allocation_fail == args[0]:
                return None
            self.next_id += 1
            self.created += 1
            self.objects[self.next_id] = {'kind':args[0], 'x':0, 'y':0, 'w':0, 'h':0,
                                         'source':None, 'opa':255, 'started':0}
            return self.next_id
        ident = args[0]
        assert ident in self.objects, f'Access to deleted object: {ident}'
        obj = self.objects[ident]
        if op == 'delete':
            self.deleted += 1
            del self.objects[ident]
        elif op == 'source':
            path = args[1]
            self.source_sets += 1
            if path is None:
                obj['source'] = None
                return
            if obj['kind']=='gif' and self.gif_limit is not None:
                others=sum(o['kind']=='gif' and o['source'] is not None
                           for key,o in self.objects.items() if key!=ident)
                if others>=self.gif_limit:
                    obj.update(w=0,h=0,source=None)
                    return
            prefix = '/sd/apps/aquarium/' if obj['kind']=='gif' else 'S:/apps/aquarium/'
            if obj['kind']=='gif' and path.startswith('S:/'):
                # Observed on HoloCubic 1.208: this binding silently rejects
                # the LVGL drive prefix, unlike lv_img_set_src.
                obj.update(w=0,h=0,source=None)
                return
            assert path.startswith(prefix), f'Wrong {obj["kind"]} path: {path}'
            relative = path.removeprefix(prefix)
            assert relative not in self.missing_files
            path = ROOT / 'package' / relative
            failed = (self.decode_failure,) if isinstance(self.decode_failure,str) else (self.decode_failure or ())
            if relative in failed:
                obj.update(w=0, h=0, source=None)
                return
            frames, durations = asset(path)
            obj.update(w=frames[0].width,h=frames[0].height,source=path,
                       started=self.lua.globals().now)
        elif op == 'pos':
            x,y = args[1:]
            assert all(math.isfinite(n) and int(n)==n for n in (x,y))
            assert -500 <= x <= 500 and -300 <= y <= 300
            obj.update(x=x,y=y)
        elif op == 'size':
            obj.update(w=args[1],h=args[2])
        elif op == 'opa':
            assert 0 <= args[1] <= 255
            obj['opa'] = args[1]
        elif op == 'text':
            obj['text'] = args[1]
        elif op in ('width','height'):
            age = (self.lua.globals().now-obj['started'])%4294967296
            if obj['source'] and age < self.layout_delay_ms:
                return 0  # Native LVGL defers content geometry until display refresh.
            return obj['w' if op=='width' else 'h']

    def image(self, scale=2):
        out = Image.new('RGBA',(320,240),'#102c40')
        now = self.lua.globals().now
        for obj in self.objects.values():
            if obj['source']:
                frames,durations = asset(obj['source'])
                elapsed = ((now-obj['started'])%4294967296)%sum(durations)
                index = 0
                while elapsed >= durations[index] and index < len(frames)-1:
                    elapsed -= durations[index]
                    index += 1
                frame = frames[index].copy()
                if obj['opa'] != 255:
                    frame.putalpha(frame.getchannel('A').point(lambda a:round(a*obj['opa']/255)))
                out.alpha_composite(frame,(obj['x'],obj['y']))
            elif obj['kind']=='label' and obj.get('text'):
                draw = ImageDraw.Draw(out)
                draw.rectangle((obj['x'],obj['y'],310,97),fill='#102c40')
                draw.text((obj['x']+3,obj['y']+3),obj['text'],font=ImageFont.load_default(),fill='white')
        return out.convert('RGB').resize((320*scale,240*scale),Image.Resampling.LANCZOS)


def compact_png(image, destination, colors=256, rgb=False):
    indexed = image.quantize(colors=colors,dither=Image.Dither.NONE)
    (indexed.convert('RGB') if rgb else indexed).save(destination,optimize=True)


def save_gif(frames, destination, duration=100):
    sample = Image.new('RGB',(320*len(frames[::12]),240))
    for i,frame in enumerate(frames[::12]):
        sample.paste(frame,(i*320,0))
    palette = sample.quantize(colors=256,dither=Image.Dither.NONE)
    encoded = [frame.quantize(palette=palette,dither=Image.Dither.NONE) for frame in frames]
    encoded[0].save(destination,save_all=True,append_images=encoded[1:],
                    duration=duration,loop=0,optimize=True,disposal=1)


def preview():
    dest = ROOT / 'preview'
    dest.mkdir(exist_ok=True)
    for name in ('reef','shark'):
        sim = Simulator()
        assert sim.app.mode=='ready', sim.app.reason
        if name=='shark':
            while not sim.app.state.shark.active:
                sim.advance(100)
            count = math.ceil(sim.app.state.shark.duration/100)+8
            still_at = count//2
        else:
            count, still_at = 140,0
        frames = []
        for index in range(count):
            sim.advance(100)
            frames.append(sim.image(1))
            if index==still_at:
                sim.image(2).save(dest / f'{name}.png',optimize=True)
        save_gif(frames,dest / f'{name}.gif')
        sim.app.stop()
    featured = Image.new('RGB',(1280,480))
    for i,name in enumerate(('reef','shark')):
        with Image.open(dest / f'{name}.png') as frame:
            featured.paste(frame,(i*640,0))
    featured.save(dest / 'featured.png',optimize=True)
    sizes = {p.name:p.stat().st_size for p in sorted(dest.iterdir()) if p.suffix in ('.png','.gif')}
    (dest / 'asset-sizes.json').write_text(json.dumps(sizes,indent=2)+'\n')
    print(f'Generated photographic previews: {sum(sizes.values()):,} bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args = parser.parse_args()
    if args.preview:
        preview()
