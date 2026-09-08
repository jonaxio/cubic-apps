from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'tools'))
from simulator import Simulator


class AquariumTests(unittest.TestCase):
    def ready(self,**kwargs):
        sim=Simulator(**kwargs);sim.advance(100)
        self.assertEqual(sim.app.mode,'ready',sim.app.reason)
        return sim

    def test_one_native_decoder_with_sd_path_and_no_frame_io(self):
        sim=self.ready(gif_limit=1)
        self.assertEqual(len(sim.objects),1)
        self.assertEqual(next(iter(sim.objects.values()))['kind'],'gif')
        before=sim.created,len(sim.logs),sim.source_sets
        for _ in range(100):sim.advance(100)
        self.assertEqual((sim.created,len(sim.logs),sim.source_sets),before)
        self.assertFalse(list(sim.lua.globals().key.handlers.items()))

    def test_scene_boundaries_and_rare_shark_keep_same_object(self):
        sim=self.ready(gif_limit=1)
        ident=sim.app.node
        sim.advance(31900)
        self.assertEqual(sim.app.state.scene,'shark')
        self.assertEqual(sim.app.state.visits,1)
        sim.advance(32000)
        self.assertEqual(sim.app.state.scene,'reef')
        self.assertIn(sim.app.state.loops,(2,3))
        loops=sim.app.state.loops
        sim.advance(32000*loops-100)
        self.assertEqual(sim.app.state.scene,'reef')
        sim.advance(100)
        self.assertEqual(sim.app.state.scene,'shark')
        self.assertEqual(sim.app.node,ident)
        self.assertEqual(sim.created,1)
        self.assertEqual(len(sim.logs),2)

    def test_long_run_reuses_decoder_and_does_not_write_logs(self):
        sim=self.ready(gif_limit=1)
        for _ in range(3600):sim.advance(1000)
        self.assertEqual(sim.app.mode,'ready')
        self.assertTrue(25<=sim.app.state.visits<=40)
        self.assertEqual(sim.created,1)
        self.assertEqual(len(sim.logs),2)

    def test_delayed_geometry_waits_without_discarding_scene(self):
        sim=Simulator(layout_delay_ms=500)
        for _ in range(4):sim.advance(100)
        self.assertEqual(sim.app.mode,'starting')
        self.assertEqual(sim.deleted,0)
        sim.advance(100)
        self.assertEqual(sim.app.mode,'ready')

    def test_corrupt_scene_falls_back_and_corrupt_poster_stops_retrying(self):
        sim=Simulator(decode_failure=('assets/reef.gif','assets/poster.jpg'))
        sim.advance(2000)
        self.assertEqual(sim.app.mode,'static')
        self.assertIn('reef.gif',sim.app.reason)
        sim.advance(2000)
        self.assertEqual(sim.app.mode,'error')
        self.assertIn('poster.jpg',sim.app.reason)
        before=sim.created,len(sim.logs)
        sim.advance(10000)
        self.assertEqual((sim.created,len(sim.logs)),before)

    def test_missing_api_or_file_keeps_static_poster(self):
        for kwargs in ({'missing':('lv_gif_create',)}, {'missing_files':('assets/shark.gif',)}):
            sim=Simulator(**kwargs)
            sim.advance(500)
            self.assertEqual(sim.app.mode,'static')
            self.assertEqual(len(sim.objects),2)
            self.assertEqual(sim.app.state.visits,0)
            self.assertTrue(any(o['source'] and o['source'].name=='poster.jpg' for o in sim.objects.values()))

    def test_late_scene_failure_keeps_static_poster(self):
        sim=self.ready(decode_failure='assets/shark.gif')
        sim.advance(32000);sim.advance(2000)
        self.assertEqual(sim.app.mode,'static')
        self.assertIn('shark.gif',sim.app.reason)

    def test_wrap_and_long_stall_switch_at_most_once(self):
        sim=self.ready(now=4294967280)
        sim.advance(31900)
        self.assertEqual(sim.app.state.scene,'shark')
        sim.advance(1000000)
        self.assertEqual(sim.app.state.scene,'reef')
        self.assertEqual(sim.app.state.visits,1)

    def test_exit_reload_and_stale_callback_release_owned_objects(self):
        sim=self.ready()
        for _ in range(5):
            old,callback=sim.app,sim.app.timer.fn
            sim.reload();callback()
            self.assertFalse(old.running)
            sim.advance(100)
            self.assertEqual(sim.app.mode,'ready')
            self.assertEqual(len(sim.objects),1)
        sim.lua.globals().exiting=True;sim.advance(100)
        self.assertEqual(sim.created,sim.deleted)
        self.assertFalse(sim.objects)
        sim.app.stop()
        self.assertIsNone(sim.lua.globals().AQUARIUM_APP)

    def test_exit_while_waiting_for_layout(self):
        sim=Simulator(layout_delay_ms=500)
        sim.lua.globals().exiting=True;sim.advance(100)
        self.assertFalse(sim.app.running)
        self.assertFalse(sim.objects)

    def test_log_and_timer_failures_are_bounded(self):
        sim=self.ready(write_ok=False)
        self.assertFalse(sim.app.log_saved)
        for kwargs in ({'timer_ok':False},{'timer_void':True},{'allocation_fail':'gif'}):
            sim=Simulator(**kwargs)
            self.assertEqual(sim.app.mode,'static')
            sim.app.stop()
            self.assertEqual(sim.created,sim.deleted)


if __name__=='__main__':unittest.main()
