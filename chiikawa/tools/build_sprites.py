"""Compile generated black-key sheets into small gzip-compressed RGB565 sprite banks.

Only crop, resize, quantize and encode the generated artwork; no character is redrawn.
CSP1: magic, width:u8, height:u8, poses:u8; per pose: strip_count:u16le;
then strips (x:u8,y:u8,w:u8,h:u8, tightly packed little-endian RGB565 pixels).
Transparent runs are omitted, so rendering needs no extra image/canvas object.
"""
import gzip
import json
from pathlib import Path
import struct

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PETS = ('usagi', 'hachiware', 'chiikawa')
SIZE = (144, 160)
PARTY_SIZE = (88, 100)
# Two existing poses per guest; Hachiware plays guitar while the others dance.
PARTY_POSES = {'usagi': (3, 6), 'hachiware': (4, 5), 'chiikawa': (3, 6)}


def opaque(pixel):
    # Generated sheets use pure black as the key; dark cocoa outlines stay opaque.
    return max(pixel[:3]) > 20


def cells(sheet):
    return [sheet.crop((i % 4 * 256, i // 4 * 256, (i % 4 + 1) * 256, (i // 4 + 1) * 256))
            for i in range(8)]


def frames_from_sheet(sheet):
    tiles = cells(sheet.convert('RGB'))
    bounds = []
    for tile in tiles:
        mask = Image.new('1', tile.size)
        mask.putdata([opaque(pixel) for pixel in tile.get_flattened_data()])
        bounds.append(mask.getbbox())
    if any(bound is None for bound in bounds):
        raise ValueError('Each sheet must contain eight nonempty poses')
    left, top = min(b[0] for b in bounds), min(b[1] for b in bounds)
    right, bottom = max(b[2] for b in bounds), max(b[3] for b in bounds)
    scale = min(132 / (right - left), 150 / (bottom - top))
    target = (round((right - left) * scale), round((bottom - top) * scale))
    frames = []
    for tile in tiles:
        art = tile.crop((left, top, right, bottom)).resize(target, Image.Resampling.LANCZOS)
        frame = Image.new('RGB', SIZE)
        frame.paste(art, ((SIZE[0] - target[0]) // 2, SIZE[1] - target[1] - 2))
        mask = Image.new('1', SIZE)
        mask.putdata([opaque(pixel) for pixel in frame.get_flattened_data()])
        ink_bottom = mask.getbbox()[3]
        aligned = Image.new('RGB', SIZE)
        aligned.paste(frame, (0, SIZE[1] - 2 - ink_bottom))
        frames.append(aligned)
    return frames


def strips(frame):
    pixels = frame.load()
    active, done = {}, []
    for y in range(frame.height + 1):
        runs = []
        if y < frame.height:
            start = None
            for x in range(frame.width + 1):
                on = x < frame.width and opaque(pixels[x, y])
                if on and start is None:
                    start = x
                if not on and start is not None:
                    runs.append((start, x - start))
                    start = None
        next_active = {}
        for x, width in runs:
            rectangle = active.pop((x, width), [x, y, width, 0])
            rectangle[3] += 1
            next_active[(x, width)] = rectangle
        done.extend(active.values())
        active = next_active
    return sorted(done, key=lambda r: (r[1], r[0]))


def rgb565(image):
    result = bytearray()
    for r, g, b in image.get_flattened_data():
        value = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        result.extend(struct.pack('<H', value))
    return result


def compile_bank(frames):
    size = frames[0].size
    assert all(frame.size == size for frame in frames)
    payload = bytearray(b'CSP1' + bytes((*size, len(frames))))
    counts, pixel_bytes = [], 0
    for frame in frames:
        rectangles = strips(frame)
        counts.append(len(rectangles))
        payload.extend(struct.pack('<H', len(rectangles)))
        for x, y, width, height in rectangles:
            data = rgb565(frame.crop((x, y, x + width, y + height)))
            payload.extend(bytes((x, y, width, height)))
            payload.extend(data)
            pixel_bytes += len(data)
    return bytes(payload), counts, pixel_bytes


def party_frames(pet, frames):
    result = []
    for index in PARTY_POSES[pet]:
        # Preserve aspect ratio and align feet to the shared meadow baseline.
        resized = frames[index].resize((88, 98), Image.Resampling.LANCZOS)
        mask = Image.new('1', resized.size)
        mask.putdata([opaque(pixel) for pixel in resized.get_flattened_data()])
        frame = Image.new('RGB', PARTY_SIZE)
        frame.paste(resized, (0, PARTY_SIZE[1] - 2 - mask.getbbox()[3]))
        result.append(frame)
    return result


def build():
    dest = ROOT / 'package/assets'
    dest.mkdir(exist_ok=True)
    gallery = Image.new('RGB', (SIZE[0] * 8, SIZE[1] * 3), '#fff6e9')
    report = {}
    trio = []
    for row, pet in enumerate(PETS):
        with Image.open(ROOT / f'artwork/sprites/{pet}-sheet.png') as sheet:
            if sheet.size != (1024, 512):
                raise ValueError('Master sheets must be 1024x512')
            frames = frames_from_sheet(sheet)
        trio.extend(party_frames(pet, frames))
        payload, counts, pixels = compile_bank(frames)
        compressed = gzip.compress(payload, compresslevel=9, mtime=0)
        (dest / f'{pet}.csp.gz').write_bytes(compressed)
        report[pet] = {'compressed_bytes': len(compressed), 'unpacked_bytes': len(payload),
                       'pixel_bytes': pixels, 'strips_per_pose': counts, 'poses': 8,
                       'frame_width': SIZE[0], 'frame_height': SIZE[1]}
        for i, frame in enumerate(frames):
            rgba = frame.convert('RGBA')
            rgba.putalpha(Image.frombytes('L', SIZE, bytes(255 if opaque(p) else 0 for p in frame.get_flattened_data())))
            gallery.paste(rgba, (i * SIZE[0], row * SIZE[1]), rgba)
        # Small browser avatars are crops/resizes of these same generated images.
        avatar = frames[0].convert('RGBA')
        avatar.putalpha(Image.frombytes('L', SIZE, bytes(255 if opaque(p) else 0 for p in frames[0].get_flattened_data())))
        avatar.save(ROOT / f'preview/{pet}-portrait.png', optimize=True)
    payload, counts, pixels = compile_bank(trio)
    compressed = gzip.compress(payload, compresslevel=9, mtime=0)
    (dest / 'party.csp.gz').write_bytes(compressed)
    report['party'] = {'compressed_bytes': len(compressed), 'unpacked_bytes': len(payload),
                       'pixel_bytes': pixels, 'strips_per_pose': counts, 'poses': len(trio),
                       'frame_width': PARTY_SIZE[0], 'frame_height': PARTY_SIZE[1]}
    gallery.quantize(colors=128, dither=Image.Dither.NONE).save(ROOT / 'preview/sprite-sheet.png', optimize=True)
    (ROOT / 'artwork/sprites/build-report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    build()
