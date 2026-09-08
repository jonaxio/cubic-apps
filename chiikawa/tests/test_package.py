import re
import gzip
import struct
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_package import REQUIRED, build
from build_sprites import frames_from_sheet, compile_bank, opaque, party_frames


class PackageTests(unittest.TestCase):
    def test_archive_is_reproducible_and_excludes_runtime_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            package = work / 'package'
            shutil.copytree(ROOT / 'package', package)
            for name in ('pet.txt', 'quiet.txt', 'settings.txt', 'debug.log'):
                (package / name).write_text('must not ship')
            first = build(package, work / 'first.zip')
            second = build(package, work / 'second.zip')
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(set(archive.namelist()), {f'apps/chiikawa/{p}' for p in REQUIRED})
                for name in REQUIRED:
                    self.assertEqual(archive.read(f'apps/chiikawa/{name}'), (package / name).read_bytes())

    def test_font_charset_and_app_version_match_current_source(self):
        source = (ROOT / 'package/main.lua').read_text()
        self.assertEqual(set(re.findall(r'[^\x00-\x7f]', source)),
                         set((ROOT / 'tools/charset.txt').read_text().strip()))
        metadata = dict(line.split(' = ', 1) for line in (ROOT / 'package/app.info').read_text().splitlines())
        self.assertIn(f'version = "{metadata["version"]}"', source)
        self.assertEqual(metadata['entry'], 'main.lua')
        self.assertEqual(metadata['icon'], 'main.png')
        self.assertEqual(metadata['kind'], 'app')
        self.assertEqual(metadata['catalog_scope'], 'community')

    def test_launcher_image_dimensions_format_and_budget(self):
        path = ROOT / 'package/main.png'
        with Image.open(path) as icon:
            self.assertEqual(icon.size, (128, 128))
            self.assertEqual(icon.mode, 'RGB')
            self.assertEqual(icon.format, 'PNG')
            icon.verify()
        self.assertLessEqual(path.stat().st_size, 16 * 1024)

    def test_sprite_banks_match_artwork_and_preserve_transparent_regions(self):
        banks, trio = {}, []
        for pet in ('usagi', 'hachiware', 'chiikawa'):
            with Image.open(ROOT / f'artwork/sprites/{pet}-sheet.png') as sheet:
                frames = frames_from_sheet(sheet)
            banks[pet] = frames
            trio.extend(party_frames(pet, frames))
        banks['party'] = trio
        for pet, frames in banks.items():
            expected, _, _ = compile_bank(frames)
            path = ROOT / f'package/assets/{pet}.csp.gz'
            data = gzip.decompress(path.read_bytes())
            self.assertEqual(data, expected)
            self.assertLess(len(data), 200000)
            self.assertLess(path.stat().st_size, (24 if pet == 'party' else 64) * 1024)
            self.assertEqual(data[4:7], bytes((*frames[0].size, len(frames))))
            position = 7
            for frame in frames:
                count, = struct.unpack_from('<H', data, position)
                position += 2
                covered = set()
                for _ in range(count):
                    x,y,w,h = data[position:position+4]
                    position += 4 + w*h*2
                    for py in range(y, y+h):
                        for px in range(x, x+w):
                            self.assertNotIn((px,py), covered)
                            covered.add((px,py))
                expected_pixels = {(x,y) for y in range(frame.height) for x in range(frame.width) if opaque(frame.getpixel((x,y)))}
                self.assertEqual(covered, expected_pixels)
                self.assertEqual(max(y for _,y in covered), frame.height - 3)
            self.assertEqual(position, len(data))


if __name__ == '__main__':
    unittest.main()
