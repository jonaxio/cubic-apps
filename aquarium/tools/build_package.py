"""Create a reproducible SD-root archive from an explicit runtime allowlist."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ('app.info', 'main.lua', 'main.png', 'info.html',
            'assets/reef.gif', 'assets/shark.gif', 'assets/poster.jpg')


def build(package, destination):
    for name in REQUIRED:
        if not (package / name).is_file():
            raise ValueError(f'Missing package file: {name}')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(destination,'w',ZIP_DEFLATED,compresslevel=9) as archive:
        for name in REQUIRED:
            entry = ZipInfo(f'apps/aquarium/{name}',date_time=(2026,9,8,0,0,0))
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry,(package / name).read_bytes(),compresslevel=9)
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == {f'apps/aquarium/{name}' for name in REQUIRED}
    if destination.stat().st_size > 4*1024*1024:
        raise ValueError('SD archive exceeds 4 MiB budget')
    return destination


if __name__ == '__main__':
    dest = build(ROOT / 'package',ROOT / 'dist/aquarium-sd.zip')
    manifest = {
        'zip_bytes':dest.stat().st_size,
        'zip_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
        'runtime':{name:{'bytes':(ROOT / 'package' / name).stat().st_size,
            'sha256':hashlib.sha256((ROOT / 'package' / name).read_bytes()).hexdigest()}
            for name in REQUIRED},
    }
    (ROOT / 'dist/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'{dest}: {dest.stat().st_size:,} bytes')
