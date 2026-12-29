"""Run the shipping Lua script with a small, explicit HoloCubic API test double.

Pillow approximates LVGL rasterization; this is not a firmware emulator.
"""
from pathlib import Path
import argparse
import math
import os
import json
import gzip
from functools import lru_cache

from lupa import LuaRuntime
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=5000)
def sprite_strip(width, height, data):
    raw = data.encode('latin-1')
    rgb = bytearray()
    for i in range(0, len(raw), 2):
        value = raw[i] | raw[i+1] << 8
        red, green, blue = (value >> 11) & 31, (value >> 5) & 63, value & 31
        rgb.extend(((red << 3) | (red >> 2), (green << 2) | (green >> 4), (blue << 3) | (blue >> 2)))
    return Image.frombytes('RGB', (width, height), bytes(rgb))


@lru_cache(maxsize=24)
def preview_font(size):
    explicit = os.environ.get('CHIIKAWA_PREVIEW_FONT')
    candidates = [Path(explicit)] if explicit else [
        Path.home() / '.local/share/holocubic-tools/NotoSansCJKsc-Medium.otf',
        Path('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'),
    ]
    for path in candidates:
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    raise FileNotFoundError('Set CHIIKAWA_PREVIEW_FONT to a local CJK font')


class Simulator:
    def __init__(self, saved=None, font_available=True, write_ok=True, quiet=None,
                 canvas_ok=True, timer_ok=True, read_throws=False, write_throws=False,
                 sprite_available=True, sprite_corrupt=False, settings=None,
                 web_available=True, time_available=True):
        # Latin-1 provides a reversible transport for binary RGB565 Lua strings.
        # Shipping UTF-8 text is decoded explicitly at the draw_text boundary.
        self.lua = LuaRuntime(unpack_returned_tuples=True, encoding='latin-1')
        self.ops = []
        self.deleted = False
        self.freed = False
        self.in_frame = False
        self.lua.globals().capture = self.capture
        self.sprite_reads = 0
        self.asset_reads = []
        self.decompressions = 0
        self.sprite_available = sprite_available
        self.sprite_corrupt = sprite_corrupt
        self.lua.globals().read_asset = self.read_asset
        self.lua.globals().unpack_asset = self.unpack_asset
        self.lua.globals().read_resource = lambda path: (ROOT / 'package' / Path(path).name).read_bytes()
        self.lua.globals().json_encode = lambda value: json.dumps(self.to_python(value), ensure_ascii=True)
        self.lua.globals().json_decode = lambda value: self.lua.table_from(json.loads(value), recursive=True) if isinstance(json.loads(value), (dict, list)) else json.loads(value)
        self.lua.execute('''
            now = 1000; exiting = false; saved = nil; writes = 0; write_attempts = 0
            function millis() return now end
            app = {exiting = function() return exiting end, route_base = function() return route_path end}
            route_path = '/chiikawa'
            sjson = {encode = function(value) return json_encode(value) end,
                     decode = function(value) return json_decode(value) end}
            clock_calendar = {year=2026, mon=9, day=8, hour=14, min=30, sec=0}
            clock_reads = 0
            time = {getlocal = function() clock_reads = clock_reads + 1; return clock_calendar end}
            httpd = {GET=0, POST=1, handlers={}}
            function httpd.dynamic(method, path, fn)
                if path == route_failure then return 'Route unavailable' end
                local id = method .. ' ' .. path
                assert(httpd.handlers[id] == nil, 'Route leaked across reload')
                httpd.handlers[id] = fn
            end
            function httpd.unregister(method, path) httpd.handlers[method .. ' ' .. path] = nil; return 1 end
            function httpd.stop() error('Must not stop the shared HTTP server') end
            key = {LEFT=1, RIGHT=2, UP=3, DOWN=4, HOME=5,
                SHORT=10, START=11, LONG_REPEAT=12, LONG_START=13, LONG_END=14, handlers={}}
            function key.on(code, fn) key.handlers[code] = fn end
            function key.off(code) key.handlers[code] = nil end
            file = {}
            function file.getcontents(path)
                if path:find('/assets/', 1, true) then return read_asset(path) end
                if path:match('/settings.html$') or path:match('/main.png$') then return read_resource(path) end
                if read_throws then error('SD read failure') end
                if path == '/sd/apps/chiikawa/pet.txt' then return saved end
                if path == '/sd/apps/chiikawa/settings.txt' then return settings_saved end
                assert(path == '/sd/apps/chiikawa/quiet.txt')
                return quiet_saved
            end
            zlib = {gunzip = function(data) return unpack_asset(data) end}
            function file.putcontents(path, value)
                write_attempts = write_attempts + 1
                if write_throws then error('SD write failure') end
                if not write_ok then return nil end
                assert(path == '/sd/apps/chiikawa/settings.txt')
                settings_saved = value
                writes = writes + 1; return true
            end
            tmr = {ALARM_AUTO=1, timers={}}
            function tmr.create()
                local timer = {active=false, age=0}
                function timer:alarm(ms, mode, fn)
                    if not timer_ok then return nil end
                    self.active=true; self.ms=ms; self.fn=fn
                    return true
                end
                function timer:unregister() self.active=false end
                function timer:interval(ms) self.ms=ms; self.age=0 end
                table.insert(tmr.timers, timer)
                return timer
            end
            function advance(ms)
                now = (now + ms) % 4294967296
                for _, timer in ipairs(tmr.timers) do
                    if timer.active then
                        timer.age = timer.age + ms
                        if timer.age >= timer.ms then
                            timer.age = timer.age % timer.ms
                            timer.fn()
                        end
                    end
                end
            end
            function press(code, event)
                if key.handlers[code] then key.handlers[code](event or key.SHORT) end
            end
            LV_IMG_CF_TRUE_COLOR = 4
            function lv_scr_act() return 0 end
            function lv_obj_clean(id) assert(id == 0) end
            function lv_canvas_create(parent, w, h, fmt)
                assert(parent == 0 and w == 320 and h == 240 and fmt == 4)
                if not canvas_ok then return nil end
                capture('create'); return 1
            end
            function lv_obj_set_pos(id, x, y) assert(id == 1 and x == 0 and y == 0) end
            function lv_font_load(path) if font_available then return 2 end end
            function lv_font_free(id) assert(id == 2); capture('free') end
            function lv_obj_del(id) assert(id == 1); capture('delete') end
            function lv_canvas_frame_begin(id) assert(id == 1); capture('begin') end
            function lv_canvas_frame_end(id) assert(id == 1); capture('end') end
            function lv_canvas_fill_bg(id, color, opa) capture('fill', color) end
            function lv_canvas_draw_rect(id, x, y, w, h, dsc) capture('rect', x,y,w,h,dsc) end
            function lv_canvas_draw_line(id, x1,y1,x2,y2,color,opa,width)
                capture('line',x1,y1,x2,y2,color,width)
            end
            function lv_canvas_draw_arc(id,x,y,r,first,last,color,opa,width)
                capture('arc',x,y,r,first,last,color,width)
            end
            function lv_canvas_draw_text(id,x,y,w,value,dsc) capture('text',x,y,w,value,dsc) end
            function lv_canvas_blit_rgb565(id,x,y,w,h,data)
                assert(id == 1 and #data == w*h*2)
                capture('blit',x,y,w,h,data)
            end
        ''')
        self.lua.globals().saved = saved
        self.lua.globals().font_available = font_available
        self.lua.globals().write_ok = write_ok
        self.lua.globals().quiet_saved = quiet
        self.lua.globals().settings_saved = settings
        self.lua.globals().canvas_ok = canvas_ok
        self.lua.globals().timer_ok = timer_ok
        self.lua.globals().read_throws = read_throws
        self.lua.globals().write_throws = write_throws
        if not web_available:
            self.lua.globals().httpd = None
        if not time_available:
            self.lua.globals().time = None
        self.frames = 0
        self.reload()

    def reload(self):
        self.lua.execute((ROOT / 'package/main.lua').read_bytes())
        self.app = self.lua.globals().CHIIKAWA_APP

    @staticmethod
    def to_python(value):
        if hasattr(value, 'items'):
            return {key: Simulator.to_python(item) for key, item in value.items()}
        return value

    def request(self, method, path, value=None, chunks=None):
        code = self.lua.globals().httpd[method]
        handler = self.lua.globals().httpd.handlers[f'{code} {path}']
        if handler is None:
            return {'status': '404 Not Found'}
        if chunks is None:
            chunks = [] if value is None else [json.dumps(value)]
        stream = iter(chunks)
        req = self.lua.table_from({'method': code, 'getbody': lambda: next(stream, None)})
        return self.to_python(handler(req))

    def read_asset(self, path):
        self.sprite_reads += 1
        self.asset_reads.append(Path(path).name)
        if not self.sprite_available:
            return None
        if self.sprite_corrupt:
            return b'not gzip data'
        name = Path(path).name
        assert name in ('usagi.csp.gz', 'hachiware.csp.gz', 'chiikawa.csp.gz', 'party.csp.gz')
        return (ROOT / 'package/assets' / name).read_bytes()

    def unpack_asset(self, data):
        self.decompressions += 1
        return gzip.decompress(data.encode('latin-1'))

    def capture(self, op, *args):
        if op == 'create':
            self.deleted = False
        elif op == 'delete':
            assert not self.deleted
            self.deleted = True
        elif op == 'free':
            assert self.deleted or not self.lua.globals().canvas_ok, 'Font must outlive its canvas'
            self.freed = True
        elif op == 'begin':
            assert not self.deleted and not self.in_frame
            self.in_frame = True
            self.ops = []
            self.frames += 1
        elif op == 'end':
            assert self.in_frame
            self.in_frame = False
        else:
            assert self.in_frame and not self.deleted
            count = {'rect': 4, 'line': 4, 'arc': 3, 'text': 3, 'blit': 4}.get(op, 0)
            for number in args[:count]:
                assert isinstance(number, (int, float)) and math.isfinite(number)
                assert number == int(number), 'LVGL coordinates must be integers'
            # Firmware consumes descriptors synchronously. Snapshot reusable Lua tables.
            if op in ('rect', 'text'):
                args = (*args[:-1], dict(args[-1].items()))
            if op == 'text':
                args = (*args[:3], args[3].encode('latin-1').decode('utf-8'), args[4])
            self.ops.append((op, args))

    def advance(self, ms=80):
        self.lua.globals().advance(ms)

    def press(self, key, event=None):
        self.lua.globals().press(key, event)

    def image(self, scale=3):
        out = Image.new('RGB', (320 * scale, 240 * scale))
        draw = ImageDraw.Draw(out)
        def rgb(n):
            return ((int(n) >> 16) & 255, (int(n) >> 8) & 255, int(n) & 255)
        def coords(values):
            return tuple(round(v * scale) for v in values)
        for op, a in self.ops:
            if op == 'fill':
                draw.rectangle((0, 0, out.width, out.height), fill=rgb(a[0]))
            elif op == 'rect':
                x, y, w, h, d = a
                draw.rounded_rectangle(coords((x,y,x+w-1,y+h-1)),
                    radius=d['radius'] * scale, fill=rgb(d['bg_color']),
                    outline=rgb(d['border_color']) if d['border_width'] else None,
                    width=d['border_width'] * scale)
            elif op == 'line':
                x1,y1,x2,y2,color,width = a
                draw.line(coords((x1,y1,x2,y2)), fill=rgb(color), width=round(width*scale))
            elif op == 'arc':
                x,y,r,first,last,color,width = a
                draw.arc(coords((x-r,y-r,x+r,y+r)), first, last,
                         fill=rgb(color), width=round(width*scale))
            elif op == 'blit':
                x,y,w,h,data = a
                strip = sprite_strip(w,h,data).resize((w*scale,h*scale), Image.Resampling.NEAREST)
                out.paste(strip, (x*scale,y*scale))
            elif op == 'text':
                x,y,w,value,d = a
                font = preview_font(d['font_size'] * scale)
                width = draw.textlength(value, font=font)
                if d['align'] == 1:
                    x += (w - width / scale) / 2
                draw.text(coords((x,y)),value,fill=rgb(d['color']),font=font,anchor='lt')
        return out


def save_gif(frames, destination):
    # Use one palette for the whole clip to avoid shimmering colors between frames.
    sample = Image.new('RGB', (320 * len(frames[::8]), 240))
    for i, frame in enumerate(frames[::8]):
        sample.paste(frame, (i * 320, 0))
    palette = sample.quantize(colors=96, dither=Image.Dither.NONE)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    indexed[0].save(destination, save_all=True, append_images=indexed[1:],
                    duration=80, loop=0, optimize=True, disposal=1)


def preview():
    dest = ROOT / 'preview'
    for language in ('en', 'zh-CN'):
        render_scenes(dest if language == 'en' else dest / language, language)
    sizes = {str(p.relative_to(ROOT)): p.stat().st_size for p in sorted(dest.rglob('*'))
             if p.suffix in ('.png', '.gif')}
    (dest / 'asset-sizes.json').write_text(json.dumps(sizes, indent=2) + '\n')
    print(f'Generated {len(sizes)} images, {sum(sizes.values()):,} bytes total (development only)')


def render_scenes(dest, language):
    from build_images import compact_png

    def companion(pet):
        sim = Simulator(saved=pet)
        preferences = sim.app.get_settings()
        preferences.language = language
        sim.app.configure(preferences)
        return sim

    dest.mkdir(exist_ok=True)
    (dest / 'clips').mkdir(exist_ok=True)
    (dest / 'stills').mkdir(exist_ok=True)
    shots, featured = [], []
    scenes = {}
    labels = {'greet': '打招呼', 'idle': '陪伴', 'run': '跑步', 'jump': '蹦跳',
              'dance': '摇摆', 'sleep': '打盹', 'love': '贴贴', 'feed': '吃点心',
              'meal': '端碗吃饭', 'guitar': '弹吉他', 'quiet': '安静模式', 'party': '三人一起玩'}
    for pet in ('usagi', 'hachiware', 'chiikawa'):
        sim = companion(pet)
        signature = 'meal' if pet == 'usagi' else 'guitar' if pet == 'hachiware' else 'love'
        actions = ['greet', 'idle', 'run', 'jump', 'dance', 'sleep', 'love']
        actions += ['meal'] if pet == 'usagi' else ['guitar'] if pet == 'hachiware' else ['feed']
        actions += ['quiet']
        scenes[pet] = actions + ['party']
        tour = []
        for action in actions:
            frames = []
            # Explicit storyboard uses shipping Lua render/update; it is not device emulation.
            sim.app.state.quiet = action == 'quiet'
            sim.app.state.action = 'sleep' if action == 'quiet' else action
            sim.app.state.duration = 6000
            sim.app.state.elapsed = 0
            # Hold automatic schedules while presenting a named pose/action clip.
            sim.app.state.signature_at = sim.app.state.party_at = 10**12
            sim.app.state.x = sim.app.state.start_x = 160
            sim.app.state.target_x = 235
            for index in range(40):
                sim.app.update(80)
                sim.app.render()
                frame = sim.image(2).resize((320, 240), Image.Resampling.LANCZOS)
                frames.append(frame)
                if index == 15:
                    shot = sim.image(2)
                    compact_png(shot, dest / 'stills' / f'{pet}-{action}.png', 128)
                    if action == 'greet':
                        compact_png(shot, dest / f'{pet}.png', 128)
                        shots.append(shot)
                    if action == signature:
                        featured.append(shot)
            save_gif(frames, dest / 'clips' / f'{pet}-{action}.gif')
            if action not in ('idle', 'quiet', 'feed'):
                tour.extend(frames)
        save_gif(tour, dest / f'{pet}.gif')
    # Full visits use the actual timer and show the return to each selected companion.
    for pet in scenes:
        sim = companion(pet)
        sim.advance(60000)
        frames = []
        for index in range(175):
            sim.advance(80)
            frames.append(sim.image(2).resize((320, 240), Image.Resampling.LANCZOS))
            if index == 40:
                compact_png(sim.image(2), dest / f'stills/{pet}-party.png', 128)
        save_gif(frames, dest / f'clips/{pet}-party.gif')
    sim = companion('hachiware')
    preferences = sim.app.get_settings()
    preferences.show_caption = False
    sim.app.configure(preferences)
    sim.app.feed()
    sim.app.render()
    compact_png(sim.image(2), dest / 'stills/hachiware-no-caption.png', 128)
    for name, images in (('characters', shots), ('featured', featured)):
        gallery = Image.new('RGB', (640 * 3, 480), '#fff6e9')
        for i, shot in enumerate(images):
            gallery.paste(shot, (i * 640, 0))
        compact_png(gallery, dest / f'{name}.png', 128)
    if language == 'zh-CN':
        return
    (dest / 'scenes.js').write_text('window.CHIIKAWA_PREVIEW = ' + json.dumps(
        {'scenes': scenes, 'labels': labels}, ensure_ascii=False) + ';\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.preview:
        preview()
