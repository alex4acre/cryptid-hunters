"""python3 -m unittest discover -s tests   (set ARCADE_SDK to Arcade Box's arcadebox/sdk folder)"""
import os
import random
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE), os.environ.get("ARCADE_SDK", "")]
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import deals  # noqa: E402
import engine  # noqa: E402
import settings  # noqa: E402
import truck  # noqa: E402


class Prices(unittest.TestCase):
    def test_database(self):
        items = deals.load_items()
        self.assertGreater(len(items), 40)
        for i in items:
            self.assertTrue(0 < i["low"] <= i["median"] <= i["high"], i["name"])
            self.assertTrue(i["source"].startswith("https://"), i["name"])

    def test_one_choice_is_right(self):
        rng = random.Random(1)
        for item in deals.load_items():
            for condition in deals.CONDITIONS:
                piece = deals.make_piece(item, rng, condition)
                for _ in range(60):
                    prices = deals.choices(piece["value"], rng)
                    self.assertEqual(sorted(set(prices)), prices, item["name"])
                    for floor in (.28, .42):
                        great = [p for p in prices if deals.judge(p, piece["value"], floor) == "great"]
                        self.assertEqual(len(great), 1, (item["name"], piece, prices, floor))

    def test_slider_can_win(self):
        rng = random.Random(2)
        for item in deals.load_items():
            for condition in deals.CONDITIONS:
                piece = deals.make_piece(item, rng, condition)
                top = deals.slider_top(piece["value"], 100000, rng)
                verdicts = [deals.judge(deals.nice(n), piece["value"], .42) for n in range(1, top + 1)]
                self.assertIn("great", verdicts, (item["name"], piece))


class Leaning(unittest.TestCase):
    def test_any_grip(self):
        straight, right = (0, 0, 1), (.5, 0, .87)
        self.assertAlmostEqual(engine.lean_from(straight, straight, right), 0)
        self.assertAlmostEqual(engine.lean_from(right, straight, right), 1)
        self.assertLess(engine.lean_from((-.5, 0, .87), straight, right), -.6)

    def test_lift_can_be_done(self):
        """A careful player keeps it up, and one who does nothing drops it."""
        for careful in (True, False):
            carry, drops, t = truck.Carry(), 0, 0
            for _ in range(60 * 36):
                t += 1 / 60
                lean = (-1 if carry.tilt + carry.speed * .4 > .12 else 1 if carry.tilt + carry.speed * .4 < -.12 else 0) if careful else 0
                drops += carry.step(1 / 60, lean, False, truck.math.sin(t * 1.3) * .22 + truck.math.sin(t * 2.9) * .16)
            self.assertEqual(drops == 0, careful)

    def test_drive_can_be_done(self):
        d, worst, off = truck.Driving(), 0, 0
        while d.far < settings.DRIVE_LENGTH:
            error = d.x + d.turn * .4
            d.step(1 / 60, -1 if error > .1 else 1 if error < -.1 else 0, False)
            worst, off = max(worst, abs(d.sway)), max(off, abs(d.x))
        self.assertLess(off, 1)
        self.assertLess(worst, 1)
        print(f"worst sway {worst:.2f}, furthest from the middle {off:.2f}")


if __name__ == "__main__":
    unittest.main()
