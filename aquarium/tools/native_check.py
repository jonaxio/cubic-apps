"""Run shipping Lua with real LVGL image/GIF geometry and JPEG decoding.

Requires a local LVGL v8.3.11 source checkout and a C compiler. No network access,
firmware emulation, or third-party source vendoring; builds into a temporary dir.
The Lua host/timer/file API remains the simulator's test double.
"""
import argparse
import ctypes as c
from pathlib import Path
import subprocess
import tempfile

from simulator import ROOT, Simulator


def compile_bridge(source, destination):
    version = (source / 'lvgl.h').read_text()
    for name, value in [('MAJOR', 8), ('MINOR', 3), ('PATCH', 11)]:
        assert f'#define LVGL_VERSION_{name} {value}' in version, 'Use LVGL v8.3.11'
    (destination / 'lv_conf.h').write_text('''#ifndef LV_CONF_H
#define LV_CONF_H
#define LV_COLOR_DEPTH 16
#define LV_MEM_SIZE (4U * 1024U * 1024U)
#define LV_USE_SJPG 1
#define LV_USE_GIF 1
#define LV_USE_FS_STDIO 1
#define LV_FS_STDIO_LETTER 'S'
#define LV_FS_STDIO_PATH ""
#endif
''')
    output = destination / 'native.so'
    (destination / 'invalid.jpg').write_bytes(b'corrupt JPEG regression fixture')
    subprocess.run(['cc', '-O0', '-shared', '-fPIC', '-DLV_CONF_INCLUDE_SIMPLE',
                    '-I' + str(destination), '-I' + str(source),
                    str(ROOT / 'tools/native_bridge.c'),
                    *map(str, sorted((source / 'src').rglob('*.c'))),
                    '-lm', '-o', str(output)], check=True)
    lib = c.CDLL(str(output))
    for name, result, args in [
        ('init', None, []), ('create', c.c_void_p, [c.c_int]),
        ('source', None, [c.c_void_p, c.c_char_p, c.c_int]),
        ('width', c.c_int, [c.c_void_p]), ('height', c.c_int, [c.c_void_p]),
        ('delete', None, [c.c_void_p]), ('refresh', None, [c.c_uint]),
        ('decode', c.c_int, [c.c_char_p]),
    ]:
        fn = getattr(lib, 'ocean_' + name)
        fn.restype, fn.argtypes = result, args
    lib.ocean_init()
    return lib


class NativeSimulator(Simulator):
    def __init__(self, lib, entry=None, **kwargs):
        self.native, self.handles = lib, {}
        self.entry = entry or ROOT / 'package/main.lua'
        super().__init__(**kwargs)

    def reload(self):
        self.lua.execute(self.entry.read_text())
        self.app = self.lua.globals().AQUARIUM_APP

    def capture(self, op, *args):
        if op in ('width', 'height'):
            return getattr(self.native, 'ocean_' + op)(self.handles[args[0]])
        if op == 'delete' and args[0] in self.handles:
            self.native.ocean_delete(self.handles.pop(args[0]))
        result = super().capture(op, *args)
        if op == 'create' and args[0] in ('image', 'gif'):
            self.handles[result] = self.native.ocean_create(args[0] == 'gif')
            assert self.handles[result], 'Native allocation failed'
        elif op == 'source' and args[1] is not None:
            relative = args[1].removeprefix('S:/apps/aquarium/').removeprefix('/sd/apps/aquarium/')
            path = ROOT / 'package' / relative
            if relative == self.decode_failure:
                path = Path(self.native._name).parent / 'invalid.jpg'
            self.native.ocean_source(self.handles[args[0]], ('S:' + str(path)).encode(),
                                     self.objects[args[0]]['kind'] == 'gif')
        return result

    def advance(self, ms=50):
        self.native.ocean_refresh(ms)
        super().advance(ms)


def check(lib, entry=None):
    for name in ('poster.jpg',):
        assert lib.ocean_decode(('S:' + str(ROOT / 'package/assets' / name)).encode()), name
        print(name + ': native JPEG scanlines decoded')
    sim = NativeSimulator(lib, entry=entry)
    print('shipping Lua before refresh:', sim.app.mode, sim.app.reason)
    for _ in range(6):
        sim.advance()
    print('shipping Lua after refresh:', sim.app.mode, sim.app.reason)
    assert sim.app.mode == 'ready', 'Reproduced premature image-size failure'
    assert len(sim.objects) == 1
    ident=sim.app.node
    sim.advance(32000)
    sim.advance(100)
    assert sim.app.mode=='ready' and sim.app.state.scene=='shark'
    assert sim.app.node==ident and len(sim.handles)==1
    sim.app.stop()
    assert not sim.handles
    sim = NativeSimulator(lib, missing=('lv_gif_create',))
    for _ in range(6):
        sim.advance()
    assert sim.app.mode == 'static'
    sim.app.stop()
    sim = NativeSimulator(lib, decode_failure='assets/reef.gif')
    for _ in range(50):
        sim.advance()
    assert sim.app.mode == 'static' and 'reef.gif' in sim.app.reason
    assert 'observed=0x0' in sim.app.reason
    sim.app.stop()
    print('PASS: one native decoder, scene switch, delayed layout, fallback, decode failure, cleanup')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lvgl', type=Path, required=True)
    parser.add_argument('--entry', type=Path, help='Alternate Lua entry, e.g. archived v2.0.0 repro')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='ocean-lvgl-') as work:
        check(compile_bridge(args.lvgl.resolve(), Path(work)), args.entry)
