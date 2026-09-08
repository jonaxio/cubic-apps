"""Resize and compress the approved logo; no generated original enters the SD ZIP."""
import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def compact_png(image, path, colors=128, rgb=False):
    """Palette reduction; optionally store RGB for simple firmware PNG decoders."""
    reduced = image.convert('RGB').quantize(colors=colors, dither=Image.Dither.NONE)
    (reduced.convert('RGB') if rgb else reduced).save(path, optimize=True, compress_level=9)


def build(source=None):
    master = ROOT / 'artwork/logo-master.png'
    master.parent.mkdir(exist_ok=True)
    if source:
        with Image.open(source) as image:
            compact_png(image.resize((512, 512), Image.Resampling.LANCZOS), master, 256)
    with Image.open(master) as image:
        image = image.convert('RGB')
        for size, dest in ((128, ROOT / 'package/main.png'), (256, ROOT / 'preview/logo.png')):
            compact_png(image.resize((size, size), Image.Resampling.LANCZOS), dest,
                        40 if size == 128 else 96, rgb=size == 128)
            print(f'{dest.relative_to(ROOT)}: {size}x{size}, {dest.stat().st_size:,} bytes')
    if (ROOT / 'package/main.png').stat().st_size > 16 * 1024:
        raise ValueError('Launcher icon exceeds the 16 KiB budget')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='Optional generated original to import')
    build(parser.parse_args().source)
