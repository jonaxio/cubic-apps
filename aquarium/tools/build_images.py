"""Produce the Launcher icon from the compiled photographic scene."""
from PIL import Image
from simulator import ROOT,compact_png


def build():
    with Image.open(ROOT / 'package/assets/poster.jpg') as source:
        icon=source.crop((162,82,258,178)).resize((128,128),Image.Resampling.LANCZOS)
    compact_png(icon,ROOT / 'package/main.png',64,rgb=True)
    compact_png(icon.resize((256,256),Image.Resampling.LANCZOS),ROOT / 'preview/icon.png',128)
    size=(ROOT / 'package/main.png').stat().st_size
    assert size<=16*1024
    print('Launcher icon:',size,'bytes')


if __name__=='__main__':build()
