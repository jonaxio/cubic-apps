from pathlib import Path
import sys
import unittest
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'tools'))
from build_assets import keyed


class AssetTests(unittest.TestCase):
    def test_color_key_preserves_dark_skin_and_black_eyes(self):
        tile=Image.new('RGB',(24,24),(0,0,0))
        ImageDraw.Draw(tile).rectangle((5,5,18,18),fill=(10,12,18))
        tile.putpixel((11,11),(0,0,0))
        result=keyed(tile)
        self.assertEqual(result.getpixel((0,0))[3],0)
        self.assertEqual(result.getpixel((11,11))[3],255)

    def test_shipping_clips_decode_and_share_quiet_join_frames(self):
        ends={}
        for name in ('reef','shark'):
            path=ROOT / 'package/assets' / (name+'.gif')
            with Image.open(path) as source:
                self.assertEqual(source.size,(320,240))
                self.assertEqual(source.n_frames,320)
                self.assertEqual(source.info['loop'],0)
                elapsed=0; selected=[]
                for i in range(source.n_frames):
                    source.seek(i);frame=source.convert('RGB')
                    self.assertEqual(frame.size,(320,240))
                    elapsed+=source.info['duration']
                    if i in (0,1,319):selected.append(frame.tobytes())
                self.assertEqual(elapsed,32000)
                ends[name]=selected
        self.assertEqual(ends['reef'],ends['shark'])
        with Image.open(ROOT / 'package/assets/poster.jpg') as image:
            self.assertEqual((image.size,image.mode),((320,240),'RGB'))
            self.assertFalse(image.info.get('progressive',False))
            image.verify()


if __name__=='__main__':unittest.main()
