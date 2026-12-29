import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from simulator import Simulator


class SettingsTests(unittest.TestCase):
    def settings(self, sim):
        response = sim.request('GET', '/chiikawa/api/settings')
        self.assertEqual(response['status'], '200 OK')
        return json.loads(response['body'])['settings']

    def save(self, sim, **changes):
        values = self.settings(sim)
        values.update(changes)
        response = sim.request('POST', '/chiikawa/api/settings', values)
        self.assertEqual(response['status'], '200 OK', response)
        return json.loads(response['body'])['settings']

    def test_language_switch_persists_without_interrupting_a_visit(self):
        sim = Simulator(saved='hachiware')
        def texts():
            return [a[3] for op, a in sim.ops if op == 'text']
        self.assertEqual(self.settings(sim)['language'], 'en')
        self.assertIn('HACHIWARE', texts())
        sim.app.celebrate()
        sim.advance(160)
        self.save(sim, language='zh-CN')
        self.assertIn('伙伴时间', texts())
        self.assertIn('小八弹吉他，大家一起玩', texts())
        self.assertEqual((sim.app.state.action, sim.app.state.elapsed), ('party', 160))
        self.assertEqual(sim.sprite_reads, 2)
        sim.reload()
        self.assertEqual(self.settings(sim)['language'], 'zh-CN')
        self.assertIn('小八', texts())
        legacy_form = self.settings(sim)
        del legacy_form['language']
        legacy_form['party_wait'] = 99
        sim.request('POST', '/chiikawa/api/settings', legacy_form)
        self.assertEqual(self.settings(sim)['language'], 'zh-CN')
        self.assertEqual(self.settings(sim)['party_wait'], 99)
        self.save(sim, language='en')
        self.assertTrue(all(text.isascii() for text in texts()))

    def test_language_fallback_preserves_preferences(self):
        sim = Simulator(font_available=False)
        self.save(sim, language='zh-CN', pet='chiikawa', quiet=True, party_wait=88)
        self.assertTrue(all(a[3].isascii() for op, a in sim.ops if op == 'text'))
        self.assertEqual(self.settings(sim)['language'], 'zh-CN')
        raw = sim.lua.globals().settings_saved
        for field in ('', 'language=broken\n'):
            restored = Simulator(settings=raw.replace('language=zh-CN\n', field))
            values = self.settings(restored)
            self.assertEqual((values['language'], values['pet'], values['quiet'], values['party_wait']),
                             ('en', 'chiikawa', True, 88))
            self.assertEqual(restored.lua.globals().writes, 0)

    def test_web_form_persists_all_values_and_keeps_legacy_files(self):
        sim = Simulator(saved='hachiware', quiet='0')
        self.assertEqual(self.settings(sim)['pet'], 'hachiware')
        saved = self.save(sim, pet='chiikawa', quiet=True, show_caption=False,
                          party_enabled=False, party_wait=120, party_duration=8, signature_interval=45)
        self.assertEqual(sim.app.state.pet, 3)
        self.assertEqual(sim.app.state.action, 'sleep')
        self.assertEqual(sim.app.timer.ms, 160)
        self.assertEqual(sim.lua.globals().writes, 1)
        self.assertEqual(sim.lua.globals().saved, 'hachiware')
        self.assertEqual(sim.lua.globals().quiet_saved, '0')
        sim.reload()
        self.assertEqual(self.settings(sim), saved)
        self.assertEqual(sim.app.state.pet, 3)
        self.assertTrue(sim.app.state.quiet)

    def test_unchanged_form_and_read_requests_do_not_write_or_restart_animation(self):
        sim = Simulator(saved='hachiware')
        sim.advance(160)
        elapsed = sim.app.state.elapsed
        for _ in range(3):
            self.save(sim)
            self.settings(sim)
        self.assertEqual(sim.lua.globals().writes, 0)
        self.assertEqual(sim.app.state.elapsed, elapsed)
        self.assertEqual(sim.sprite_reads, 2)

    def test_failed_save_leaves_live_settings_unchanged(self):
        for fail in ({'write_ok': False}, {'write_throws': True}):
            sim = Simulator(saved='hachiware', **fail)
            original = self.settings(sim)
            response = sim.request('POST', '/chiikawa/api/settings', {**original, 'pet': 'usagi', 'quiet': True})
            self.assertEqual(response['status'], '500 Internal Server Error')
            self.assertEqual(json.loads(response['body'])['error'], 'save_failed')
            self.assertEqual(self.settings(sim), original)
            self.assertIsNone(sim.lua.globals().settings_saved)
            self.assertEqual(sim.sprite_reads, 2)

    def test_validation_rejects_malformed_out_of_range_and_large_requests(self):
        sim = Simulator()
        current = self.settings(sim)
        for changes in ({'language': 'de'}, {'language': False}, {'pet': '../other'}, {'quiet': 1}, {'show_caption': 'false'},
                        {'party_enabled': None}, {'party_wait': 29}, {'party_wait': 601},
                        {'party_duration': 4}, {'party_duration': 31},
                        {'signature_interval': 14}, {'signature_interval': 121}, {'party_wait': 31.5}):
            response = sim.request('POST', '/chiikawa/api/settings', {**current, **changes})
            self.assertEqual(response['status'], '400 Bad Request')
        for chunks in (['{'], ['{}'], ['null'], ['false'], ['[1,2]'], [' ' * 800, ' ' * 800]):
            response = sim.request('POST', '/chiikawa/api/settings', chunks=chunks)
            self.assertEqual(response['status'], '400 Bad Request')
        self.assertEqual(sim.lua.globals().writes, 0)
        self.assertEqual(self.settings(sim), current)
        encoded = json.dumps({**current, 'party_wait': 90})
        response = sim.request('POST', '/chiikawa/api/settings', chunks=[encoded[:32], encoded[32:]])
        self.assertEqual(response['status'], '200 OK')
        self.assertEqual(self.settings(sim)['party_wait'], 90)

    def test_saved_timing_controls_actual_visits_and_signature_schedule(self):
        sim = Simulator(saved='hachiware')
        self.save(sim, party_wait=30, party_duration=5, signature_interval=15)
        sim.app.render = lambda: None
        sim.advance(14960)
        self.assertNotEqual(sim.app.state.action, 'guitar')
        sim.advance(160)
        self.assertEqual(sim.app.state.action, 'guitar')
        sim.advance(14720)
        self.assertNotEqual(sim.app.state.action, 'party')
        sim.advance(160)
        self.assertEqual(sim.app.state.action, 'party')
        sim.advance(4960)
        self.assertEqual(sim.app.state.action, 'party')
        sim.advance(80)
        self.assertEqual(sim.app.state.action, 'idle')
        self.save(sim, party_enabled=False)
        for _ in range(2000):
            sim.advance()
            self.assertNotEqual(sim.app.state.action, 'party')

    def test_hide_caption_removes_text_and_panel_but_keeps_clock_and_art(self):
        sim = Simulator(saved='hachiware')
        sim.app.celebrate()
        sim.advance(160)
        self.save(sim, show_caption=False)
        self.assertEqual(sim.app.state.action, 'party')
        self.assertEqual(sim.app.state.elapsed, 160)
        for action in ('greet', 'guitar', 'party', 'sleep'):
            sim.app.state.action = action
            sim.app.render()
            self.assertFalse(any(op == 'text' and args[1] >= 214 for op, args in sim.ops))
            self.assertFalse(any(op == 'rect' and args[:4] == (8, 214, 304, 23) for op, args in sim.ops))
            self.assertTrue(any(op == 'blit' for op, _ in sim.ops))
            self.assertTrue(any(op == 'text' and args[3] == '14:30' for op, args in sim.ops))
        sim.reload()
        self.assertFalse(self.settings(sim)['show_caption'])
        self.save(sim, show_caption=True)
        self.assertTrue(any(op == 'text' and args[1] == 218 for op, args in sim.ops))

    def test_web_actions_are_immediate_without_saving(self):
        sim = Simulator(saved='hachiware')
        for action, state in (('signature', 'guitar'), ('party', 'party'), ('love', 'love')):
            response = sim.request('POST', '/chiikawa/api/action', {'action': action})
            self.assertEqual(response['status'], '200 OK')
            self.assertEqual(sim.app.state.action, state)
            self.assertEqual(sim.app.timer.ms, 80)
        self.assertEqual(sim.lua.globals().writes, 0)
        self.save(sim, quiet=True)
        response = sim.request('POST', '/chiikawa/api/action', {'action': 'party'})
        self.assertEqual(response['status'], '409 Conflict')
        response = sim.request('POST', '/chiikawa/api/action', {'action': 'invalid'})
        self.assertEqual(response['status'], '400 Bad Request')
        sim.request('POST', '/chiikawa/api/action', {'action': 'signature'})
        self.assertEqual(sim.app.state.action, 'guitar')
        for _ in range(80): sim.advance()
        self.assertEqual(sim.app.state.action, 'sleep')

    def test_corrupt_saved_preferences_fall_back_to_legacy_without_writes(self):
        for raw in ('garbage', 'version=999\n', 'version=1\npet=usagi\nquiet=bad', 'x' * 513):
            sim = Simulator(saved='hachiware', quiet='1', settings=raw)
            current = self.settings(sim)
            self.assertEqual(current['pet'], 'hachiware')
            self.assertTrue(current['quiet'])
            self.assertTrue(current['show_caption'])
            self.assertEqual(current['party_wait'], 60)
            self.assertEqual(sim.lua.globals().writes, 0)

    def test_routes_use_owned_prefix_and_cleanup_without_stopping_server(self):
        sim = Simulator()
        self.assertEqual(sim.request('GET', '/chiikawa')['headers']['location'], '/chiikawa/')
        self.assertEqual(sim.request('GET', '/chiikawa/')['type'], 'text/html; charset=utf-8')
        icon = sim.request('GET', '/chiikawa/icon.png')
        self.assertEqual(icon['body'].encode('latin-1')[:8], b'\x89PNG\r\n\x1a\n')
        sim.lua.globals().route_path = '/custom/pet'
        sim.reload()
        self.assertEqual(sim.request('GET', '/chiikawa/')['status'], '404 Not Found')
        self.assertEqual(sim.request('GET', '/custom/pet/')['status'], '200 OK')
        sim.lua.execute("httpd.handlers['0 /unrelated'] = function() return {status='200 OK'} end")
        sim.app.stop()
        self.assertEqual(list(sim.lua.globals().httpd.handlers.keys()), ['0 /unrelated'])
        sim.app.stop()

    def test_missing_web_api_and_failed_registration_keep_pet_running(self):
        sim = Simulator(web_available=False)
        self.assertTrue(sim.app.running)
        sim.app.stop()
        sim = Simulator()
        sim.lua.globals().route_failure = '/chiikawa/api/settings'
        sim.reload()
        self.assertTrue(sim.app.running)
        self.assertEqual(list(sim.lua.globals().httpd.handlers.keys()), [])
        sim.lua.globals().route_failure = None
        sim.reload()
        sim.lua.globals().exiting = True
        response = sim.request('POST', '/chiikawa/api/action', {'action': 'party'})
        self.assertEqual(response['status'], '503 Service Unavailable')
        sim.advance()
        self.assertEqual(list(sim.lua.globals().httpd.handlers.keys()), [])

    def test_clock_replaces_pet_label_updates_and_handles_unavailable_time(self):
        sim = Simulator()
        for action in ('idle', 'party', 'sleep'):
            sim.app.state.action = action
            sim.app.render()
            texts = [args[3] for op, args in sim.ops if op == 'text']
            self.assertIn('14:30', texts)
            self.assertFalse(any('PET /' in value for value in texts))
        self.assertEqual(sim.lua.globals().clock_reads, 1)
        sim.lua.globals().clock_calendar.hour = 23
        sim.lua.globals().clock_calendar.min = 59
        sim.advance(1000)
        self.assertTrue(any(op == 'text' and args[3] == '23:59' for op, args in sim.ops))
        sim.lua.globals().clock_calendar.hour = 0
        sim.lua.globals().clock_calendar.min = 0
        sim.advance(1000)
        self.assertTrue(any(op == 'text' and args[3] == '00:00' for op, args in sim.ops))
        sim.lua.execute("time.getlocal = function() error('No clock') end")
        sim.advance(1000)
        self.assertTrue(any(op == 'text' and args[3] == '--:--' for op, args in sim.ops))
        sim = Simulator(time_available=False)
        self.assertTrue(any(op == 'text' and args[3] == '--:--' for op, args in sim.ops))



if __name__ == '__main__':
    unittest.main()
