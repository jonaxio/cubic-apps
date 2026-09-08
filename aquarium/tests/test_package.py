import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'tools'))
from build_package import REQUIRED, build


class PackageTests(unittest.TestCase):
    def test_package_is_reproducible_complete_and_runtime_only(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            package = work / 'package'
            shutil.copytree(ROOT / 'package',package)
            (package / 'settings.txt').write_text('private settings')
            (package / 'debug.log').write_text('do not ship')
            (package / 'startup.log').write_text('device diagnostics, do not ship')
            first = build(package,work / 'first.zip')
            second = build(package,work / 'second.zip')
            self.assertEqual(first.read_bytes(),second.read_bytes())
            with ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(set(archive.namelist()),{f'apps/aquarium/{name}' for name in REQUIRED})
                for name in REQUIRED:
                    self.assertEqual(archive.read(f'apps/aquarium/{name}'),(package / name).read_bytes())
            (package / 'main.lua').unlink()
            with self.assertRaisesRegex(ValueError,'main.lua'):
                build(package,work / 'missing.zip')

    def test_metadata_icon_and_delivered_manifest(self):
        metadata = dict(line.split(' = ',1) for line in (ROOT / 'package/app.info').read_text().splitlines())
        source = (ROOT / 'package/main.lua').read_text()
        self.assertIn(f'version = "{metadata["version"]}"',source)
        for field,value in {'entry':'main.lua','icon':'main.png','kind':'app','catalog_scope':'community'}.items():
            self.assertEqual(metadata[field],value)
        with Image.open(ROOT / 'package/main.png') as icon:
            self.assertEqual((icon.size,icon.mode,icon.format),((128,128),'RGB','PNG'))
            icon.verify()
        self.assertLessEqual((ROOT / 'package/main.png').stat().st_size,16*1024)
        manifest = json.loads((ROOT / 'dist/manifest.json').read_text())
        archive = (ROOT / 'dist/aquarium-sd.zip').read_bytes()
        self.assertEqual(len(archive),manifest['zip_bytes'])
        self.assertEqual(hashlib.sha256(archive).hexdigest(),manifest['zip_sha256'])
        for name in REQUIRED:
            content = (ROOT / 'package' / name).read_bytes()
            self.assertEqual(hashlib.sha256(content).hexdigest(),manifest['runtime'][name]['sha256'])


if __name__ == '__main__':
    unittest.main()
