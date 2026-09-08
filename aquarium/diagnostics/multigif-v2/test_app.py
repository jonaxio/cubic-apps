import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'tools'))
from simulator import Simulator


class AquariumTests(unittest.TestCase):
    def test_eight_decoder_budget_includes_visiting_shark(self):
        sim=Simulator(gif_limit=8,layout_delay_ms=50)
        for _ in range(45):sim.advance()
        self.assertEqual(sim.app.mode,'ready',sim.app.reason)
        sim.app.state.shark.wait=0
        for _ in range(45):sim.advance()
        self.assertEqual(sim.app.mode,'ready',sim.app.reason)
        self.assertLessEqual(sum(o['kind']=='gif' for o in sim.objects.values()),8)

    def test_firmware_gif_paths_load_all_residents_and_late_shark(self):
        # The simulator reflects the on-device 1.208 A/B path probe. A bad
        # GIF source silently leaves its geometry at 0x0, not a Lua exception.
        sim=Simulator(layout_delay_ms=50)
        for _ in range(45):sim.advance()
        self.assertEqual(sim.app.mode,'ready',sim.app.reason)
        for obj in sim.objects.values():
            if obj['kind']=='gif' and obj['x']!=-200:
                self.assertIsNotNone(obj['source'])
        sim.app.state.shark.wait=0
        for _ in range(45):sim.advance()
        self.assertEqual(sim.app.mode,'ready',sim.app.reason)
        self.assertIsNotNone(sim.objects[sim.app.state.shark.node]['source'])

    def test_native_startup_and_no_per_frame_resources_or_logs(self):
        sim = Simulator()
        self.assertEqual(sim.app.mode,'ready')
        self.assertEqual(len(sim.objects),9)  # Background, shark, 2 jellyfish, 4 fish + one 3-fish school.
        self.assertEqual(len(sim.app.state.fish),5)
        self.assertEqual(len(sim.app.state.jelly),2)
        self.assertEqual(list(sim.lua.globals().key.handlers.items()),[])
        created, logs, sources = sim.created,len(sim.logs),sim.source_sets
        x = sim.app.state.fish[1].x
        for _ in range(100):
            sim.advance()
        self.assertNotEqual(sim.app.state.fish[1].x,x)
        self.assertEqual(sim.created,created)
        self.assertEqual(len(sim.logs),logs)
        self.assertEqual(sim.source_sets,sources)
        self.assertIn('mode=ready',sim.logs[-1])

    def test_missing_gif_api_leaves_still_picture_and_actionable_log(self):
        sim = Simulator(missing=('lv_gif_create',))
        self.assertEqual(sim.app.mode,'static')
        self.assertIn('GIF APIs unavailable',sim.logs[-1])
        self.assertTrue(any(obj['source'] and obj['source'].name=='poster.jpg' for obj in sim.objects.values()))
        self.assertTrue(any('startup.log' in obj.get('text','') for obj in sim.objects.values()))
        before = sim.app.state.clock
        for _ in range(20):
            sim.advance()
        self.assertEqual(sim.app.state.clock,before)
        self.assertEqual(sim.created-sim.deleted,2)

    def test_missing_and_undecodable_assets_name_the_failure(self):
        for kwargs,expected in [({'missing_files':('assets/clown_r.gif',)},'clown_r.gif'),
                                ({'decode_failure':'assets/ocean.jpg'},'ocean.jpg'),
                                ({'decode_failure':'assets/jelly_r.gif'},'jelly_r.gif')]:
            sim = Simulator(**kwargs)
            # The initial big clown faces left; trigger its right-facing source below.
            if sim.app.mode=='ready':
                sim.app.state.fish[1].dir=1
                sim.advance()
            for _ in range(45):sim.advance()
            self.assertEqual(sim.app.mode,'static')
            self.assertIn(expected,sim.logs[-1])
            self.assertEqual(len(sim.objects),2)
        sim=Simulator(missing=('lv_gif_create',),missing_files=('assets/poster.jpg',))
        self.assertEqual(sim.app.mode,'error')
        self.assertIn('poster.jpg',sim.logs[-1])
        self.assertTrue(any('unable to start' in obj.get('text','') for obj in sim.objects.values()))

    def test_delayed_layout_does_not_discard_valid_images(self):
        sim=Simulator(layout_delay_ms=200)
        self.assertEqual(sim.app.mode,'starting')
        for _ in range(3):sim.advance()
        self.assertEqual(sim.app.mode,'starting')
        self.assertEqual(sim.deleted,0)
        self.assertEqual(len(sim.logs),1)
        sim.advance()
        self.assertEqual(sim.app.mode,'ready')
        self.assertEqual(sim.created,9)
        self.assertFalse(list(sim.app.image_checks.items()))
        self.assertEqual(len(sim.logs),2)

    def test_both_images_timeout_once_with_measured_sizes(self):
        sim=Simulator(now=4294967280,decode_failure=('assets/ocean.jpg','assets/poster.jpg'))
        for _ in range(39):sim.advance()
        self.assertEqual(sim.app.mode,'starting')
        sim.advance()
        self.assertEqual(sim.app.mode,'static')
        self.assertIn('observed=0x0 expected=320x240 waited_ms=2000',sim.app.reason)
        for _ in range(40):sim.advance()
        self.assertEqual(sim.app.mode,'error')
        self.assertIn('ocean.jpg',sim.app.reason)
        self.assertIn('poster.jpg',sim.app.reason)
        created,logs=sim.created,len(sim.logs)
        for _ in range(100):sim.advance()
        self.assertEqual((sim.created,len(sim.logs)),(created,logs))
        self.assertEqual(len(sim.objects),1)
        sim.app.stop()
        self.assertEqual(sim.created,sim.deleted)

    def test_delayed_fallback_and_exit_during_startup(self):
        sim=Simulator(layout_delay_ms=150,missing=('lv_gif_create',))
        for _ in range(50):sim.advance()
        self.assertEqual(sim.app.mode,'static')
        self.assertEqual(len(sim.objects),2)
        self.assertFalse(list(sim.app.image_checks.items()))
        sim.app.stop()
        sim=Simulator(layout_delay_ms=200)
        old,callback=sim.app,sim.app.timer.fn
        sim.reload()
        callback()
        self.assertFalse(old.running)
        self.assertEqual(sim.app.mode,'starting')
        sim.lua.globals().exiting=True
        sim.advance()
        self.assertEqual(len(sim.objects),0)
        self.assertFalse(list(sim.app.image_checks.items()))

    def test_late_gif_source_waits_for_layout_without_reloading(self):
        sim=Simulator(layout_delay_ms=150)
        for _ in range(4):sim.advance()
        sh=sim.app.state.shark
        sh.wait=0
        sim.advance()
        self.assertEqual(sim.app.mode,'ready')
        sources=sim.source_sets
        for _ in range(4):sim.advance()
        self.assertEqual(sim.source_sets,sources)
        self.assertFalse(list(sim.app.image_checks.items()))

    def test_failed_log_write_does_not_prevent_running(self):
        sim=Simulator(write_ok=False)
        self.assertEqual(sim.app.mode,'ready')
        self.assertFalse(sim.app.log_saved)
        count=len(sim.logs)
        for _ in range(20):
            sim.advance()
        self.assertEqual(len(sim.logs),count)

    def test_shark_schedule_over_an_hour(self):
        sim=Simulator()
        state,sh=sim.app.state,sim.app.state.shark
        first=sh.wait
        self.assertTrue(28000 <= first <= 42000)
        starts,ends,directions=[],[],set()
        for _ in range(14400):
            active=sh.active
            sim.app.update(250)
            if sh.active and not active:
                starts.append(state.clock);directions.add(sh.dir)
                self.assertTrue(16000 <= sh.duration <= 20000)
                self.assertEqual(sh.x,-90 if sh.dir==1 else 410)
            elif active and not sh.active:
                ends.append(state.clock)
                self.assertTrue(55000 <= sh.wait <= 95000)
        self.assertTrue(30 < len(starts) < 52)
        self.assertEqual(directions,{-1,1})
        self.assertLess(starts[0]-first,250)
        for i in range(1,len(starts)):
            self.assertTrue(55000 <= starts[i]-ends[i-1] <= 95250)
        self.assertEqual(state.visits,len(starts))

    def test_long_run_only_turns_after_leaving_the_frame(self):
        sim=Simulator()
        for tick in range(24000):  # 20 minutes of native object updates.
            before=[(f.x,f.dir) for f in sim.app.state.fish.values()]
            sim.advance()
            self.assertEqual(sim.app.mode,'ready')
            for f,(old_x,old_dir) in zip(sim.app.state.fish.values(),before):
                margin=f.width/2+12
                self.assertTrue(-margin <= f.x <= 320+margin)
                self.assertLessEqual(abs(f.y-f.home_y),13.01)
                self.assertTrue(math.isfinite(f.x+f.y))
                if f.dir != old_dir:
                    self.assertTrue(f.x+f.width/2<0 or f.x-f.width/2>320)
            if tick%1000==0:
                self.assertEqual(sim.created,9)
        self.assertGreater(sim.app.state.visits,5)
        self.assertEqual(len(sim.logs),2)

    def test_nearby_fish_accelerate_then_recover(self):
        sim=Simulator()
        f,sh=sim.app.state.fish[1],sim.app.state.shark
        sh.active,sh.dir,sh.elapsed,sh.duration,sh.home_y=True,1,8000,16000,f.home_y
        f.x,f.dir=190,1
        sim.app.update(50)
        self.assertEqual(f.alert,1400)
        self.assertGreater(f.x-190,f.speed*.05)
        self.assertEqual(f.dir,1)  # No visible mirror flip during avoidance.
        sh.active,sh.wait=False,95000
        for _ in range(30):sim.app.update(50)
        self.assertEqual(f.alert,0)

    def test_shark_gif_is_paused_between_visits_and_reused(self):
        sim=Simulator()
        sh=sim.app.state.shark
        self.assertIsNone(sim.objects[sh.node]['source'])
        sh.wait=0
        sim.advance()
        self.assertIsNotNone(sim.objects[sh.node]['source'])
        ident=sh.node
        sh.elapsed=sh.duration-10
        sim.advance()
        self.assertFalse(sh.active)
        self.assertIsNone(sim.objects[ident]['source'])
        self.assertEqual(sim.objects[ident]['x'],-200)
        sh.wait=0
        sim.advance()
        self.assertEqual(sh.node,ident)
        self.assertEqual(sim.created,9)

    def test_wrap_stall_and_nonpositive_delta(self):
        sim=Simulator(now=4294967280)
        sim.advance(50)
        self.assertEqual(sim.app.state.clock,50)
        sim.advance(10000)
        self.assertEqual(sim.app.state.clock,300)
        x=sim.app.state.fish[1].x
        sim.app.update(-10);sim.app.update(0)
        self.assertEqual(sim.app.state.clock,300)
        self.assertEqual(sim.app.state.fish[1].x,x)

    def test_render_is_pure_and_does_not_reload_sources(self):
        sim=Simulator()
        state=sim.app.state
        before=(state.clock,state.fish[1].x,state.shark.wait,sim.source_sets,sim.created)
        for _ in range(20):sim.app.render()
        self.assertEqual(before,(state.clock,state.fish[1].x,state.shark.wait,sim.source_sets,sim.created))

    def test_exit_reload_stale_callbacks_and_repeated_stop(self):
        sim=Simulator()
        for _ in range(8):
            old,callback=sim.app,sim.app.timer.fn
            sim.reload()
            self.assertFalse(old.running)
            before=sim.app.state.clock
            callback()
            self.assertEqual(sim.app.state.clock,before)
            self.assertEqual(len(sim.objects),9)
            self.assertEqual(sum(bool(t.active) for t in sim.lua.globals().tmr.timers.values()),1)
        sim.lua.globals().exiting=True
        sim.advance()
        self.assertFalse(sim.app.running)
        self.assertEqual(sim.created,sim.deleted)
        self.assertEqual(len(sim.objects),0)
        sim.app.stop();sim.app.render();sim.app.update(50)
        self.assertIsNone(sim.lua.globals().AQUARIUM_APP)

    def test_allocations_and_timer_failures_cleanup_or_fallback(self):
        for kwargs in ({'allocation_fail':'gif'},{'timer_ok':False}):
            sim=Simulator(**kwargs)
            self.assertEqual(sim.app.mode,'static')
            self.assertEqual(len(sim.objects),2)
            sim.app.stop()
            self.assertEqual(sim.created,sim.deleted)
        sim=Simulator(allocation_fail='image')
        self.assertEqual(sim.app.mode,'error')
        self.assertEqual(len(sim.objects),1)
        sim.app.stop()
        self.assertEqual(sim.created,sim.deleted)


if __name__=='__main__':
    unittest.main()
