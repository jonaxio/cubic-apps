import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'tools'))
from check_install import inspect


class InstallTests(unittest.TestCase):
    def test_complete_card_and_existing_user_log(self):
        with tempfile.TemporaryDirectory() as temporary:
            card=Path(temporary)
            target=card / 'apps/aquarium'
            shutil.copytree(ROOT / 'package',target)
            (target / 'startup.log').write_text('mode=static\ndetail=GIF APIs unavailable\n')
            result=inspect(card)
            self.assertTrue(result['ok'])
            self.assertIn('GIF APIs unavailable',result['startup_log'])
            self.assertTrue(inspect(target)['ok'])

    def test_extra_directory_missing_assets_and_old_entry_are_reported(self):
        with tempfile.TemporaryDirectory() as temporary:
            card=Path(temporary)
            target=card / 'apps/aquarium'
            shutil.copytree(ROOT / 'package',target / 'package')
            result=inspect(card)
            self.assertFalse(result['ok'])
            self.assertTrue(any('Extra package/' in message for message in result['problems']))
            shutil.rmtree(target)
            shutil.copytree(ROOT / 'package',target)
            (target / 'assets/shark.gif').unlink()
            (target / 'main.lua').write_text('-- old entry')
            result=inspect(card)
            self.assertFalse(result['ok'])
            self.assertIn('Missing runtime file: assets/shark.gif',result['problems'])
            self.assertIn('Changed, old or incomplete runtime file: main.lua',result['problems'])


if __name__=='__main__':
    unittest.main()
