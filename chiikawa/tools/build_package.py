"""Build a reproducible SD-root ZIP from an explicit runtime-only allowlist."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ('main.lua', 'app.info', 'info.html', 'main.png', 'settings.html',
            'font/ui_14.bin', 'font/OFL-NotoSansCJK.txt',
            'assets/usagi.csp.gz', 'assets/hachiware.csp.gz', 'assets/chiikawa.csp.gz',
            'assets/party.csp.gz')


def build(package, destination):
    for name in REQUIRED:
        if not (package / name).is_file():
            raise ValueError(f'Missing package file: {name}')
    destination.parent.mkdir(exist_ok=True)
    with ZipFile(destination, 'w', ZIP_DEFLATED, compresslevel=9) as archive:
        for name in REQUIRED:
            entry = ZipInfo(f'apps/chiikawa/{name}', date_time=(2026, 9, 8, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (package / name).read_bytes(), compresslevel=9)
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == {f'apps/chiikawa/{name}' for name in REQUIRED}
    if destination.stat().st_size > 256 * 1024:
        raise ValueError('SD ZIP exceeds the 256 KiB illustrated-app size budget')
    return destination


if __name__ == '__main__':
    dest = build(ROOT / 'package', ROOT / 'dist/chiikawa-sd.zip')
    manifest = {
        'zip_bytes': dest.stat().st_size,
        'zip_sha256': hashlib.sha256(dest.read_bytes()).hexdigest(),
        'runtime': {name: {'bytes': (ROOT / 'package' / name).stat().st_size,
                          'sha256': hashlib.sha256((ROOT / 'package' / name).read_bytes()).hexdigest()}
                    for name in REQUIRED},
    }
    (ROOT / 'dist/manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'{dest}: {dest.stat().st_size:,} bytes')
