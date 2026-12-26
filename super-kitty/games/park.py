"""Duck dropped her apples. Some are in the bushes, and the rat has the last one."""
import math
import random
from functools import lru_cache

import pygame

import art
import core
from core import W, H, center, controls, feet, frame, now, panel, say, screen, sfx

from .common import hero, win


@lru_cache(maxsize=4)
def bush(shake):
    p = art.Pen(70, 46)
    for x, y, r in ((18, 30, 15), (52, 30, 15), (35, 20, 18), (35, 33, 14)):
        p.dot((74, 170, 92), x + shake, y, r)
    for x, y in ((22, 24), (44, 16), (52, 32), (32, 32)):
        p.dot((255, 170, 210), x + shake, y, 3.4)
    return p.done()


def play(level):
    kinds = {1: ["apple"] * 6, 2: ["apple"] * 7, 3: ["apple"] * 9}[level]
    hidden = {1: 2, 2: 4, 3: 5}[level]
    bg = art.meadow(11, horizon=64).copy()
    pygame.draw.ellipse(bg, (96, 180, 236), (300, 96, 130, 46))
    pygame.draw.ellipse(bg, (160, 216, 250), (318, 102, 70, 16))
    feet_tree = art.place("park")
    for x in (40, 230, 446):
        bg.blit(feet_tree, (x - 50, -14))
    spots = [(120, 130), (215, 120), (290, 175), (400, 170), (440, 235), (350, 235), (240, 235), (130, 200), (190, 170),
             (60, 150)]
    random.shuffle(spots)
    apples = [{"x": x, "y": y, "bush": i < hidden, "got": False} for i, (x, y) in enumerate(spots[:len(kinds) - 1])]
    total = len(kinds)
    x, y, left, walk = 80.0, 230.0, False, 0
    rat = None
    got, idle = 0, 0
    bits, flying = core.Bits(), []
    say("how_park")
    while got < total or flying:
        dx, dy = controls.x, controls.y
        k = 2.6 / (math.hypot(dx, dy) or 1)
        x = max(24, min(W - 24, x + dx * k))
        y = max(104, min(H - 8, y + dy * k))
        walk = walk + 1 if dx or dy else 0
        idle += 1
        left = dx < 0 if dx else left
        for a in apples:
            if a["got"] or math.hypot(a["x"] - x, (a["y"] - y) * 1.3) > 27:
                continue
            idle = 0
            if a["bush"]:       # it rolls out of the bush
                a["bush"] = False
                a["out"] = 24
                sfx("scrub")
                bits.burst(a["x"], a["y"] - 16, [(74, 170, 92), (255, 170, 210)], 14, 3)
            elif a.get("out", 0) <= 0:
                a["got"] = True
                got += 1
                sfx("pick")
                flying.append([a["x"], a["y"] - 10, got - 1, 0])
                if got == total - 1:
                    say("park_rat")
                    sfx("squeak")
                    rat = [W - 60.0 if x < W / 2 else 60.0, 130.0, random.random() * 6, 0]
        if rat and got == total - 1:
            # He runs in big loops, slower than she is, and rests now and then
            rat[3] += 1
            away = math.atan2(rat[1] - y, rat[0] - x)
            near = math.hypot(rat[0] - x, rat[1] - y)
            pull = math.atan2(170 - rat[1], W / 2 - rat[0])
            go = away if near < 110 and 50 < rat[0] < W - 50 and 112 < rat[1] < H - 16 else pull
            rat[2] += math.sin(go - rat[2]) * .12
            pace = 1.55 - .3 * (level == 1) if rat[3] % 200 < 140 else .25
            rat[0] = max(30, min(W - 30, rat[0] + math.cos(rat[2]) * pace))
            rat[1] = max(106, min(H - 10, rat[1] + math.sin(rat[2]) * pace))
            if near < 26:
                got += 1
                sfx("match")
                sfx("squeak")
                bits.burst(rat[0], rat[1] - 20, n=24)
                flying.append([rat[0], rat[1] - 40, got - 1, 0])

        screen.blit(bg, (0, 0))
        things = [(y, hero("stand", walk // 6, 62, left), x), (120, art.friend("duck", "cheer" if got == total else "sad" if not got else "stand", now() // 14, 56), 40)]
        for a in apples:
            if a["got"]:
                continue
            if a["bush"]:
                wiggle = now() % 90 < 24
                things.append((a["y"] + 4, bush(2 * (now() // 4 % 2) if wiggle else 0), a["x"]))
            else:
                out = a["out"] = max(0, a.get("out", 0) - 1)
                hint = 5 * abs(math.sin(now() * .12)) if idle > 300 else 0
                things.append((a["y"] + 1, art.thing("apple", 26), a["x"], 26 * math.sin(out / 24 * math.pi) + hint))
        if rat:
            pose = "sad" if got == total else "cheer" if rat[3] % 200 >= 140 else "stand"
            things.append((rat[1], art.friend("rat", pose, now() // 4, 54, math.cos(rat[2]) < 0), rat[0]))
            if got < total:
                things.append((rat[1] + 1, art.thing("apple", 24), rat[0], 46))
        for t in sorted(things, key=lambda t: t[0]):
            feet(t[1], t[2], t[0] - (t[3] if len(t) > 3 else 0))
        panel((W / 2 - total * 15 - 6, 4, total * 30 + 12, 34), (255, 250, 220))
        landed = got - len(flying)
        for i in range(total):
            center(art.thing("apple", 26, i >= landed), W / 2 + (i - (total - 1) / 2) * 30, 21)
        for f in flying:
            f[3] += 1 / 26
            tx = W / 2 + (f[2] - (total - 1) / 2) * 30
            center(art.thing("apple", 26), f[0] + (tx - f[0]) * f[3], f[1] + (21 - f[1]) * f[3])
        flying = [f for f in flying if f[3] < 1]
        bits.draw()
        frame()
    win("duck")
