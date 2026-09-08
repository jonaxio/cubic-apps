import sys
from pathlib import Path
import unittest
import gzip
import struct

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from simulator import Simulator


class AppTests(unittest.TestCase):
    def test_signature_appears_promptly_at_start_selection_and_wake(self):
        for pet, signature in (('usagi', 'meal'), ('hachiware', 'guitar'), ('chiikawa', 'feed')):
            sim = Simulator(saved=pet)
            for _ in range(38):
                sim.advance()
            self.assertEqual(sim.app.state.action, signature)
        sim = Simulator()
        sim.press(2)
        for _ in range(38):
            sim.advance()
        self.assertEqual(sim.app.state.action, 'guitar')
        sim.app.toggle_quiet()
        for _ in range(400):
            sim.advance(160)
        self.assertEqual(sim.app.state.action, 'sleep')
        sim.app.toggle_quiet()
        for _ in range(38):
            sim.advance()
        self.assertEqual(sim.app.state.action, 'guitar')

    def test_hachiware_guitar_has_a_bounded_wait_between_performances(self):
        sim = Simulator(saved='hachiware')
        sim.app.render = lambda: None
        last_guitar = 0
        for ms in range(80, 600001, 80):
            sim.advance()
            if sim.app.state.action in ('guitar', 'party'):
                last_guitar = ms  # Hachiware also plays guitar throughout the trio scene.
            self.assertLessEqual(ms - last_guitar, 36000)

    def test_party_visits_after_one_minute_and_returns_to_selected_pet(self):
        for pet, selected in (('usagi', 1), ('hachiware', 2), ('chiikawa', 3)):
            sim = Simulator(saved=pet)
            sim.app.render = lambda: None
            for _ in range(749):
                sim.advance()
                self.assertNotEqual(sim.app.state.action, 'party')
            for _ in range(3):
                sim.advance()
            self.assertEqual(sim.app.state.action, 'party')
            for _ in range(152):
                sim.advance()
            self.assertNotEqual(sim.app.state.action, 'party')
            self.assertEqual(sim.app.state.pet, selected)
            self.assertEqual(sim.lua.globals().writes, 0)
            for _ in range(740):
                sim.advance()
                self.assertNotEqual(sim.app.state.action, 'party')
            for _ in range(12):
                sim.advance()
            self.assertEqual(sim.app.state.action, 'party')

    def test_selection_greeting_and_persistence(self):
        sim = Simulator(saved='hachiware\n')
        self.assertEqual(sim.app.state.pet, 2)
        self.assertEqual(sim.app.state.action, 'greet')
        sim.press(2, 11)  # START must not double-select on release.
        self.assertEqual(sim.app.state.pet, 2)
        sim.press(2)
        self.assertEqual(sim.app.state.pet, 3)
        self.assertIn('pet=chiikawa\n', sim.lua.globals().settings_saved)
        sim.press(2)
        self.assertEqual(sim.app.state.pet, 1)
        sim.press(1)
        self.assertEqual(sim.app.state.pet, 3)
        sim.reload()
        self.assertEqual(sim.app.state.pet, 3)
        self.assertEqual(sim.app.state.action, 'greet')

    def test_random_actions_return_to_idle_and_stay_on_screen(self):
        for pet, signature in (('usagi', {'meal'}), ('hachiware', {'guitar'}), ('chiikawa', {'feed'})):
            sim = Simulator(saved=pet)
            seen, previous, last_state = set(), None, 'greet'
            expected = {'run','jump','dance','sleep','love'} | signature
            for _ in range(15000):  # 20 simulated minutes per pet, no sleeping.
                sim.advance()
                s = sim.app.state
                self.assertTrue(80 <= s.x <= 240)
                if s.action == 'idle':
                    self.assertTrue(6000 <= s.duration <= 14000)
                if s.action in expected:
                    seen.add(s.action)
                    if s.action != last_state:
                        self.assertNotEqual(s.action, previous)
                        previous = s.action
                elif s.action == 'party':
                    previous = None  # The visit is itself an intervening action.
                last_state = s.action
            self.assertEqual(seen, expected)
            self.assertEqual(sim.lua.globals().writes, 0)

    def test_interactions_interrupt_and_selection_resets_position(self):
        sim = Simulator()
        sim.press(4)
        self.assertIn(sim.app.state.action, ('run','jump','dance','sleep','meal','love'))
        sim.press(3)
        self.assertEqual(sim.app.state.action, 'love')
        for _ in range(30):
            sim.advance()
        self.assertEqual(sim.app.state.action, 'idle')
        sim.app.state.x = 72
        sim.press(1)
        self.assertEqual(sim.app.state.x, 160)
        self.assertEqual(sim.app.state.action, 'greet')

    def test_corrupt_storage_missing_font_and_failed_write(self):
        sim = Simulator(saved='garbage', font_available=False, write_ok=False)
        self.assertEqual(sim.app.state.pet, 1)
        sim.press(2)
        self.assertEqual(sim.app.state.pet, 2)
        for op, args in sim.ops:
            if op == 'text':
                self.assertTrue(args[3].isascii())

    def test_reload_and_exit_cleanup(self):
        sim = Simulator()
        old = sim.app
        sim.reload()
        self.assertFalse(old.running)
        timers = list(sim.lua.globals().tmr.timers.values())
        self.assertEqual(sum(bool(t.active) for t in timers), 1)
        self.assertIsNone(sim.lua.globals().key.handlers[5])
        sim.lua.globals().exiting = True
        sim.advance()
        self.assertFalse(sim.app.running)
        self.assertTrue(sim.deleted and sim.freed)
        self.assertEqual(list(sim.lua.globals().key.handlers.items()), [])
        sim.app.stop()  # Idempotent teardown.
        sim.advance()

    def test_clock_wrap_and_stall(self):
        sim = Simulator()
        sim.lua.globals().now = 4294967280
        sim.reload()
        sim.advance(80)
        self.assertEqual(sim.app.state.elapsed, 80)
        sim.advance(10000)
        self.assertEqual(sim.app.state.elapsed, 330)

    def test_all_poses_fit_display(self):
        sim = Simulator()
        for pet in (1, 2, 3):
            sim.app.select(pet - sim.app.state.pet)
            for action in ('greet','idle','run','jump','dance','sleep','love','feed','guitar','meal','party'):
                for x in (80, 160, 240):
                    for tick in range(0, 12001 if action == 'party' else 6400, 80):
                        s = sim.app.state
                        s.pet, s.action, s.x = pet, action, x
                        s.elapsed, s.clock, s.target_x, s.start_x = tick, tick, 240, 80
                        sim.app.render()
                        for op, a in sim.ops:
                            if op == 'rect':
                                px,py,w,h,_ = a
                                self.assertTrue(0 <= px and px+w <= 320, (pet,action,a))
                                self.assertTrue(0 <= py and py+h <= 240, (pet,action,a))
                            if op == 'blit':
                                px,py,w,h,data = a
                                self.assertEqual(len(data), w*h*2)
                                self.assertTrue(0 <= px and px+w <= 320, (pet,action,a[:4]))
                                # Artwork stays below the header and above the footer.
                                self.assertTrue(34 <= py and py+h <= 204, (pet,action,a[:4]))
                            if op == 'line':
                                x1,y1,x2,y2,_,_ = a
                                self.assertTrue(0 <= min(x1,x2) <= max(x1,x2) < 320)
                                self.assertTrue(0 <= min(y1,y2) <= max(y1,y2) < 240)
                            if op == 'arc':
                                px,py,r,*_ = a
                                self.assertTrue(0 <= px-r and px+r < 320)
                                self.assertTrue(0 <= py-r and py+r < 240)
                            if op == 'text':
                                px,py,w,_,_ = a
                                self.assertTrue(0 <= px and px+w <= 320)
                                self.assertTrue(0 <= py < 240)

    def test_long_press_feed_and_quiet_ignore_repeat_and_release(self):
        sim = Simulator()
        sim.press(3, 11)
        self.assertEqual(sim.app.state.action, 'greet')
        sim.press(3, 13)
        self.assertEqual(sim.app.state.action, 'meal')
        sim.advance(240)
        for event in (12, 12, 14):
            sim.press(3, event)
        self.assertEqual(sim.app.state.elapsed, 240)
        sim.press(4, 13)
        self.assertTrue(sim.app.state.quiet)
        self.assertIn('quiet=1\n', sim.lua.globals().settings_saved)
        for event in (12, 12, 14):
            sim.press(4, event)
        self.assertTrue(sim.app.state.quiet)
        self.assertEqual(sim.lua.globals().writes, 1)
        sim.reload()
        self.assertTrue(sim.app.state.quiet)
        self.assertEqual(sim.app.state.action, 'sleep')
        sim.press(4, 13)
        self.assertFalse(sim.app.state.quiet)
        self.assertIn('quiet=0\n', sim.lua.globals().settings_saved)
        self.assertEqual(sim.app.state.action, 'greet')

    def test_quiet_stays_asleep_and_resumes_after_interactions(self):
        sim = Simulator(quiet='1')
        for _ in range(1000):
            sim.advance(160)
            self.assertEqual(sim.app.state.action, 'sleep')
        for key, event in ((3, 10), (3, 13), (4, 10), (2, 10)):
            sim.press(key, event)
            self.assertNotEqual(sim.app.state.action, 'sleep')
            for _ in range(100):
                sim.advance()
            self.assertEqual(sim.app.state.action, 'sleep')
            self.assertAlmostEqual(sim.app.state.x, 160, delta=1)

    def test_rest_timer_rate_and_immediate_wake(self):
        sim = Simulator(quiet='1')
        self.assertEqual(sim.app.timer.ms, 160)
        frames = sim.frames
        sim.advance(80)
        self.assertEqual(sim.frames, frames)
        sim.advance(80)
        self.assertEqual(sim.frames, frames + 1)
        sim.press(3)
        self.assertEqual(sim.app.timer.ms, 80)
        sim.advance(80)
        self.assertEqual(sim.app.state.elapsed, 80)
        for _ in range(30):
            sim.advance(80)
        self.assertEqual(sim.app.timer.ms, 160)

    def test_failed_preferences_are_visible_and_not_retried_each_frame(self):
        for kwargs in ({'write_ok': False}, {'write_throws': True}):
            sim = Simulator(font_available=False, **kwargs)
            sim.press(2)
            self.assertEqual(sim.app.state.pet, 2)
            self.assertTrue(any('Save failed' in a[3] for op,a in sim.ops if op == 'text'))
            attempts = sim.lua.globals().write_attempts
            for _ in range(80):
                sim.advance()
            self.assertEqual(sim.lua.globals().write_attempts, attempts)
            self.assertFalse(any('Save failed' in a[3] for op,a in sim.ops if op == 'text'))
        sim = Simulator(saved='hachiware', read_throws=True, quiet='invalid')
        self.assertEqual(sim.app.state.pet, 1)
        self.assertFalse(sim.app.state.quiet)

    def test_noop_selection_and_stopped_app_have_no_side_effects(self):
        sim = Simulator()
        sim.app.select(0)
        sim.app.select(3)
        self.assertEqual(sim.lua.globals().writes, 0)
        sim.app.stop()
        elapsed, frames = sim.app.state.elapsed, sim.frames
        sim.app.select(1)
        sim.app.feed()
        sim.app.toggle_quiet()
        sim.app.update(80)
        sim.app.render()
        self.assertEqual(sim.lua.globals().writes, 0)
        self.assertEqual(sim.app.state.elapsed, elapsed)
        self.assertEqual(sim.frames, frames)

    def test_start_failure_cleans_up_and_key_during_exit_is_ignored(self):
        for failure in ('canvas_ok', 'timer_ok'):
            sim = Simulator()
            sim.lua.globals()[failure] = False
            with self.assertRaises(Exception):
                sim.reload()
            self.assertIsNone(sim.lua.globals().CHIIKAWA_APP)
            self.assertEqual(list(sim.lua.globals().key.handlers.items()), [])
            self.assertTrue(sim.freed)
            self.assertFalse(any(t.active for t in sim.lua.globals().tmr.timers.values()))
        sim = Simulator()
        sim.lua.globals().exiting = True
        sim.press(2)
        self.assertFalse(sim.app.running)
        self.assertEqual(sim.lua.globals().writes, 0)

    def test_main_hint_omits_physical_keys_and_english_fallback_covers_new_scenes(self):
        for font_available in (True, False):
            sim = Simulator(font_available=font_available)
            for action in ('idle','meal','guitar','feed','sleep','party'):
                sim.app.state.action = action
                for elapsed in (0, 3500, 7000):
                    sim.app.state.elapsed = elapsed
                    sim.app.render()
                    for op,a in sim.ops:
                        if op == 'text':
                            for hint in ('左右换伙伴', '上键', '下键', '长按', 'L/R', 'UP', 'DOWN'):
                                self.assertNotIn(hint, a[3])
                            if not font_available:
                                self.assertTrue(a[3].isascii())
            sim.app.state.quiet = True
            sim.app.state.action = 'sleep'
            sim.app.render()
            for op,a in sim.ops:
                if op == 'text':
                    self.assertNotIn('下键', a[3])
                    self.assertNotIn('DOWN', a[3])

    def test_sprite_bank_is_loaded_once_per_character_and_released_on_stop(self):
        sim = Simulator(saved='hachiware')
        self.assertEqual(sim.app.assets.pet, 'hachiware')
        self.assertEqual(sim.app.assets.poses, 8)
        self.assertEqual(sim.app.party_assets.poses, 6)
        self.assertLess(sim.app.party_assets.pixel_bytes, 48 * 1024)
        self.assertEqual((sim.sprite_reads, sim.decompressions), (2, 2))
        self.assertEqual(sim.asset_reads, ['hachiware.csp.gz', 'party.csp.gz'])
        for action in ('idle','run','guitar','love','sleep'):
            sim.app.state.action = action
            for _ in range(80):
                sim.advance(80)
        self.assertEqual((sim.sprite_reads, sim.decompressions), (2, 2))
        sim.press(2)
        self.assertEqual(sim.app.assets.pet, 'chiikawa')
        self.assertEqual((sim.sprite_reads, sim.decompressions), (3, 3))
        self.assertEqual(sim.asset_reads, ['hachiware.csp.gz', 'party.csp.gz', 'chiikawa.csp.gz'])
        sim.app.select(0)
        self.assertEqual(sim.sprite_reads, 3)
        old = sim.app
        sim.reload()
        self.assertIsNone(old.assets)
        self.assertIsNone(old.party_assets)
        sim.app.stop()
        self.assertIsNone(sim.app.assets)
        self.assertIsNone(sim.app.party_assets)

    def test_missing_corrupt_or_unsupported_artwork_shows_error_without_retry_loop(self):
        for kwargs in ({'sprite_available': False}, {'sprite_corrupt': True}):
            sim = Simulator(font_available=False, **kwargs)
            self.assertIsNotNone(sim.app.assets.error)
            self.assertFalse(any(op == 'blit' for op,_ in sim.ops))
            self.assertTrue(any('artwork unavailable' in a[3] for op,a in sim.ops if op == 'text'))
            for _ in range(50):
                sim.advance()
            self.assertEqual(sim.sprite_reads, 2)
        sim = Simulator()
        sim.lua.globals().lv_canvas_blit_rgb565 = None
        sim.reload()
        self.assertTrue(sim.app.running)
        self.assertIsNotNone(sim.app.assets.error)

    def test_malformed_decoded_artwork_is_rejected_before_rendering(self):
        invalid = (
            b'WRONG',
            b'CSP1' + bytes((144,160,7)),
            b'CSP1' + bytes((144,160,8)) + struct.pack('<H',1601),
            b'CSP1' + bytes((144,160,8)) + struct.pack('<H',1) + bytes((143,0,2,1)) + b'xxxx',
            b'CSP1' + bytes((144,160,8)) + struct.pack('<H',1) + bytes((0,0,1,1)),
        )
        for data in invalid:
            sim = Simulator()
            sim.lua.globals().read_asset = lambda path, content=gzip.compress(data): content
            sim.reload()
            self.assertTrue(sim.app.running)
            self.assertIsNotNone(sim.app.assets.error)
            self.assertFalse(any(op == 'blit' for op,_ in sim.ops))

    def test_signature_interaction_uses_two_distinct_illustrated_poses(self):
        for pet, action, interval in (('usagi','meal',480), ('hachiware','guitar',320), ('chiikawa','feed',480)):
            sim = Simulator(saved=pet)
            sim.press(3,13)
            self.assertEqual(sim.app.state.action, action)
            first = [a[4] for op,a in sim.ops if op == 'blit']
            self.assertTrue(first)
            sim.app.update(interval / 2)
            sim.app.update(interval / 2)
            sim.app.render()
            second = [a[4] for op,a in sim.ops if op == 'blit']
            self.assertNotEqual(first, second)
            self.assertEqual(sim.sprite_reads, 2)

    def test_party_does_not_read_assets_or_change_preferences(self):
        sim = Simulator(saved='chiikawa')
        for _ in range(900):
            sim.advance()
        self.assertEqual(sim.app.state.action, 'party')
        blits = [a for op, a in sim.ops if op == 'blit']
        self.assertTrue(any(x < 100 for x, _, _, _, _ in blits))
        self.assertTrue(any(120 <= x < 200 for x, _, _, _, _ in blits))
        self.assertTrue(any(x > 220 for x, _, _, _, _ in blits))
        self.assertEqual((sim.sprite_reads, sim.decompressions), (2, 2))
        self.assertEqual(sim.lua.globals().writes, 0)
        self.assertEqual(sim.app.state.pet, 3)

    def test_party_respects_quiet_and_direct_interactions(self):
        sim = Simulator(quiet='1')
        sim.app.render = lambda: None
        for _ in range(1200):
            sim.advance(160)
            self.assertEqual(sim.app.state.action, 'sleep')
        sim.app.toggle_quiet()
        for _ in range(740):
            sim.advance()
            self.assertNotEqual(sim.app.state.action, 'party')
        sim.press(3)  # Interaction postpones the visit by another minute.
        for _ in range(740):
            sim.advance()
            self.assertNotEqual(sim.app.state.action, 'party')
        for _ in range(12):
            sim.advance()
        self.assertEqual(sim.app.state.action, 'party')
        sim.press(2)
        self.assertEqual(sim.app.state.pet, 2)
        self.assertEqual(sim.app.state.action, 'greet')
        for _ in range(740):
            sim.advance()
            self.assertNotEqual(sim.app.state.action, 'party')
        for _ in range(12):
            sim.advance()
        self.assertEqual(sim.app.state.action, 'party')
        sim.app.toggle_quiet()
        for _ in range(1200):
            sim.advance(160)
            self.assertEqual(sim.app.state.action, 'sleep')

    def test_party_uses_real_elapsed_time_across_wrap_and_stalls(self):
        sim = Simulator()
        sim.lua.globals().now = 4294967280
        sim.reload()
        sim.advance(59920)
        self.assertNotEqual(sim.app.state.action, 'party')
        self.assertEqual(sim.app.state.elapsed, 250)  # Solo motion remains capped.
        sim.advance(160)
        self.assertEqual(sim.app.state.action, 'party')
        self.assertEqual(sim.app.state.elapsed, 0)
        sim.advance(10000)
        self.assertEqual(sim.app.state.action, 'party')
        self.assertEqual(sim.app.state.elapsed, 10000)
        sim.advance(2000)
        self.assertEqual(sim.app.state.action, 'idle')
        sim.advance(60000)
        self.assertEqual(sim.app.state.action, 'party')
        sim.advance(600000)  # Missed visits do not replay in a burst.
        self.assertEqual(sim.app.state.action, 'idle')
        sim.advance(160)
        self.assertNotEqual(sim.app.state.action, 'party')

    def test_missing_party_bank_keeps_solo_animation_without_retrying(self):
        for invalid in (None, b'bad gzip', gzip.compress(b'CSP1' + bytes((144, 160, 8)))):
            sim = Simulator(saved='hachiware', font_available=False)
            read_asset = sim.read_asset
            sim.lua.globals().read_asset = lambda path, data=invalid: data if path.endswith('party.csp.gz') else read_asset(path)
            sim.reload()
            self.assertIsNotNone(sim.app.party_assets.error)
            self.assertIsNone(sim.app.assets.error)
            self.assertTrue(any('Trio artwork missing' in a[3] for op, a in sim.ops if op == 'text'))
            self.assertTrue(any(op == 'blit' for op, _ in sim.ops))
            reads = sim.sprite_reads
            decompressions = sim.decompressions
            sim.app.render = lambda: None
            for _ in range(1700):
                sim.advance()
                self.assertNotEqual(sim.app.state.action, 'party')
            self.assertEqual(sim.sprite_reads, reads)
            self.assertEqual(sim.decompressions, decompressions)


if __name__ == '__main__':
    unittest.main()
