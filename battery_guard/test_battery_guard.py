"""python3 -m unittest test_battery_guard   (no hardware needed)"""
import os, tempfile, unittest
from pathlib import Path
import battery_guard
from battery_guard import Guard, Reading, Limits, read_temps, run
def R(v=3.9, out=False, t=(25, 26), p=60): return Reading(v, p, out, t)
class Rules(unittest.TestCase):
    def looks(self, g, r, n):
        for _ in range(n): d = g.look(r)
        return d
    def test_unplugged_and_healthy_keeps_running(self):          # what the old script got wrong
        self.assertIsNone(self.looks(Guard(), R(4.1), 20000).shutdown)
    def test_flat_battery_shuts_down_after_30_s_not_before(self):
        g = Guard(); self.assertIsNone(self.looks(g, R(3.1), 5).shutdown); self.assertIn("3.10", g.look(R(3.1)).shutdown)
    def test_short_dip_is_forgiven(self):
        g = Guard(); self.looks(g, R(3.1), 5); g.look(R(3.5)); self.assertIsNone(self.looks(g, R(3.1), 5).shutdown)
    def test_low_cells_on_outside_power_may_charge(self):
        d = self.looks(Guard(), R(3.0, out=True), 100); self.assertIsNone(d.shutdown); self.assertTrue(d.charge)
    def test_unknown_outside_power_counts_as_unplugged(self): self.assertTrue(self.looks(Guard(), R(3.1, out=None), 6).shutdown)
    def test_gauge_fault_shuts_down_after_10_minutes_unplugged_not_before(self):
        for v in (None, 0.0, 9.9):
            g = Guard(); self.assertIsNone(self.looks(g, R(v), 119).shutdown); self.assertIn("no sensible", g.look(R(v)).shutdown)
    def test_gauge_fault_on_outside_power_keeps_running(self): self.assertIsNone(self.looks(Guard(), R(None, out=True), 5000).shutdown)
    def test_one_good_reading_clears_the_gauge_fault(self):
        g = Guard(); self.looks(g, R(None), 119); g.look(R(3.9)); self.assertIsNone(self.looks(g, R(None), 119).shutdown)
    def test_far_too_flat_is_flat_not_a_fault(self): self.assertIn("1.90", self.looks(Guard(), R(1.9), 6).shutdown)
    def test_boiling_cell_is_hot_not_a_fault(self):
        for t in (100.0, 125.0): d = self.looks(Guard(), R(t=(25, t)), 6); self.assertTrue(d.shutdown); self.assertFalse(d.charge)
    def test_a_crashing_board_ends_in_a_shutdown(self):
        class B:
            def read(self): raise OSError("bus")
            def set_charge(self, on): raise OSError("pin")
        self.assertIn("no sensible", run(B(), Guard(), dry=True, looks=500, sleep=lambda s: None))
    def test_a_failed_shutdown_is_tried_again(self):
        class B:
            def read(self): return R(3.0)
            def set_charge(self, on): pass
        tries, old = [], battery_guard.power_off
        battery_guard.power_off = lambda: (tries.append(1), len(tries) == 3)[1]
        try: self.assertIn("3.00", run(B(), Guard(), looks=50, sleep=lambda s: None)); self.assertEqual(len(tries), 3)
        finally: battery_guard.power_off = old
    def test_gauge_fault_does_not_reset_the_count(self):
        g = Guard(); self.looks(g, R(3.1), 5); g.look(R(None)); self.assertTrue(g.look(R(3.1)).shutdown)
    def test_charging_stops_hot_and_waits_to_cool(self):
        g = Guard(); self.assertTrue(g.look(R(t=(30, 30))).charge); self.assertFalse(g.look(R(t=(30, 42))).charge)
        self.assertFalse(g.look(R(t=(39, 40))).charge); self.assertTrue(g.look(R(t=(37, 38))).charge)
    def test_charging_stops_cold(self):
        g = Guard(); g.look(R()); self.assertFalse(g.look(R(t=(3, 20))).charge); self.assertFalse(g.look(R(t=(5, 20))).charge); self.assertTrue(g.look(R(t=(6, 20))).charge)
    def test_one_dead_sensor_stops_charging(self):
        for t in ((25, None), (25,), (), (25, 300)): self.assertFalse(Guard().look(R(t=t)).charge)
    def test_never_charges_beyond_the_makers_limits(self):
        for a in range(-20, 80):
            for b in range(-20, 80):
                g = Guard(); g.look(R()); 
                if g.look(R(t=(a, b))).charge: self.assertTrue(0 < min(a, b) and max(a, b) < 45, (a, b))
    def test_very_hot_shuts_down_even_on_one_sensor(self): self.assertTrue(self.looks(Guard(), R(t=(None, 58)), 6).shutdown)
    def test_sensor_files(self):
        with tempfile.TemporaryDirectory() as q:
            for i, a in enumerate(("aa : crc=1 YES\naa t=23125\n", "aa : crc=1 NO\naa t=23125\n", "aa : crc=1 YES\naa t=85000\n", "")):
                os.mkdir(f"{q}/28-{i}"); Path(f"{q}/28-{i}/w1_slave").write_text(a)
            self.assertEqual(read_temps(q), (23.125, None, None, None))
    def test_loop_drives_the_pin(self):
        class B:
            seq = [R(t=(30, 30)), R(t=(50, 50)), R(3.0, t=(30, 30))]; got = []
            def read(self): return self.seq.pop(0) if len(self.seq) > 1 else self.seq[0]
            def set_charge(self, on): self.got.append(on)
        b = B(); why = run(b, Guard(), dry=True, looks=50, sleep=lambda s: None)
        self.assertIn("3.00", why); self.assertEqual(b.got[:3], [True, False, True]); self.assertFalse(b.got[-1])
if __name__ == "__main__": unittest.main()
