"""Read-only installation audit: SD root or an extracted aquarium directory."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def inspect(location, manifest=None):
    location = Path(location)
    manifest = manifest or json.loads((ROOT / 'dist/manifest.json').read_text())
    directory = location if (location / 'app.info').is_file() else location / 'apps/aquarium'
    problems = []
    if not (directory / 'app.info').is_file():
        problems.append(f'Missing {directory / "app.info"}')
        if (directory / 'package/app.info').is_file():
            problems.append('Extra package/ directory: copy package contents into apps/aquarium/.')
        if (location / 'aquarium/apps/aquarium/app.info').is_file():
            problems.append('Extra aquarium/ directory: extract the ZIP at the SD root.')
        return {'ok':False,'directory':str(directory),'problems':problems}
    text = (directory / 'app.info').read_text(encoding='utf-8-sig')
    fields = dict(line.split('=',1) for line in text.splitlines() if '=' in line)
    fields = {key.strip():value.strip() for key,value in fields.items()}
    for key,value in {'kind':'app','entry':'main.lua','icon':'main.png'}.items():
        if fields.get(key) != value:
            problems.append(f'app.info: expected {key} = {value}')
    for name, expected in manifest['runtime'].items():
        path = directory / name
        if not path.is_file():
            problems.append(f'Missing runtime file: {name}')
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected['sha256']:
            problems.append(f'Changed, old or incomplete runtime file: {name}')
    report = {'ok':not problems,'directory':str(directory),'version':fields.get('version'),
              'problems':problems,'note':'File checks do not verify installed firmware compatibility.'}
    log = directory / 'startup.log'
    if log.is_file():
        report['startup_log'] = log.read_text(errors='replace')[:4096]
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('location',type=Path,help='SD root or apps/aquarium directory')
    args = parser.parse_args()
    result = inspect(args.location)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result['ok'] else 1)
