"""Regenerate the LVGL font using an explicitly supplied Noto font and converter."""
import argparse
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--font', required=True, type=Path, help='NotoSansCJKsc-Medium.otf')
parser.add_argument('--converter', required=True, type=Path, help='lv_font_conv.js (1.5.3)')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
source = (root / 'package/main.lua').read_text()
symbols = ''.join(sorted(set(re.findall(r'[^\x00-\x7f]', source))))
(root / 'tools/charset.txt').write_text(symbols + '\n')
subprocess.run(['node', str(args.converter), '--size', '14', '--bpp', '2',
                '--format', 'bin', '--font', str(args.font), '-r', '0x20-0x7F',
                '--symbols', symbols, '--no-kerning',
                '-o', str(root / 'package/font/ui_14.bin')], check=True)
