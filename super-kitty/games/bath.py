"""Scrub the muddy puppy, rinse, and dry. Only the stick is needed."""
import math
import random

import pygame

import art
import core
from core import W, H, center, controls, feet, frame, now, panel, say, screen, sfx

from .common import hero, win


def mud(size, color=(122, 82, 52)):
    p = art.Pen(60, 60, size / 60)
    for x, y, r in ((30, 30, 18), (16, 26, 10), (43, 36, 11), (32, 14, 9), (24, 44, 9)):
        p.dot(color, x, y, r)
    p.dot(art.shade(color, 26), 25, 24, 6)
    return p.done(0)


def room():
    s = pygame.Surface((W, H))
    s.fill((190, 232, 246))
    for x in range(0, W, 40):
        for y in range(0, 200, 40):
            pygame.draw.rect(s, (208, 242, 252), (x + 1, y + 1, 38, 38), border_radius=4)
    s.fill((240, 206, 170), (0, 208, W, 62))
    for x in range(0, W, 60):
        s.fill((226, 188, 150), (x, 208, 2, 62))
    s.fill((160, 120, 100), (0, 206, W, 3))
    return s.convert()


def tub():
    p = art.Pen(300, 90)
    p.poly((150, 212, 250), (18, 16), (282, 16), (252, 80), (48, 80))
    p.box((120, 190, 240), 6, 4, 288, 18, 9)
    p.dot((255, 214, 64), 66, 82, 7), p.dot((255, 214, 64), 234, 82, 7)
    p.box((220, 242, 255), 40, 34, 14, 26, 7)
    return p.done()


def play(level):
    bg, bath = room(), tub()
    px, py = W / 2, 222
    places = [(-26, -114), (24, -116), (-48, -92), (50, -92), (-2, -98), (0, -70), (-28, -72), (30, -70),
              (-56, -74), (57, -74), (12, -84), (-20, -92)]
    random.shuffle(places)
    spots = [{"x": px + x, "y": py + y, "left": 1.0, "turn": random.randrange(3)} for x, y in places[:(7, 9, 12)[level - 1]]]
    sizes = [mud(s) for s in (14, 24, 34, 44)]
    foam = [art.thing("foam", s) for s in (18, 28, 38, 46)]
    drops = [art.thing("drop", s) for s in (10, 14, 18, 22)]
    x, y = 100.0, 120.0
    bits = core.Bits()
    big = art.friend("puppy", "stand", 0, 176)
    glad = art.friend("puppy", "cheer", 0, 176)
    for stage, (tool, line, pics) in enumerate((("sponge", "how_bath", sizes), ("shower", "bath_rinse", foam),
                                                ("towel", "bath_dry", drops))):
        say(line)
        for s in spots:
            s["left"] = 1.0
        idle = rub = 0
        while any(s["left"] > 0 for s in spots):
            dx, dy = controls.x, controls.y
            k = 3.6 / (math.hypot(dx, dy) or 1)
            x, y = max(20, min(W - 20, x + dx * k)), max(24, min(H - 40, y + dy * k))
            idle += 1
            touching = False
            for s in spots:
                if s["left"] > 0 and (dx or dy or controls.held("a")) and math.hypot(s["x"] - x, s["y"] - y) < 34:
                    touching = True
                    s["left"] -= .05 if stage else .034
                    idle = 0
                    if s["left"] <= 0:
                        sfx("pop")
                        bits.burst(s["x"], s["y"], [(255, 255, 255), (180, 226, 255)], 10, 2.5)
            rub += touching
            if touching and rub % 14 == 1:
                sfx("scrub", .4)
            screen.blit(bg, (0, 0))
            wag = int(2 * math.sin(now() * .3)) if touching else 0
            feet(glad if touching or stage == 2 else big, px + wag, py + 12)
            for s in spots:
                if stage == 0 and s["left"] <= 0:       # soap stays for the shower
                    center(foam[2], s["x"], s["y"])
                if stage == 1 and s["left"] <= 0:
                    center(drops[1], s["x"], s["y"])
                if s["left"] > 0:
                    grow = 1 if idle > 260 and now() % 30 < 15 else 0
                    center(pics[min(3, int(s["left"] * 3) + grow)], s["x"], s["y"])
            screen.blit(bath, (px - 150, 166))
            for i in range(9):
                center(foam[1 + i % 3], px - 120 + i * 30, 172 + 2 * math.sin(now() * .05 + i))
            feet(hero("cheer" if touching else "stand", now() // 10 if touching else 0, 84), 48, 258)
            for i, t in enumerate(("sponge", "shower", "towel")):
                panel((W - 50, 10 + i * 46, 42, 42), (255, 250, 220) if i == stage else (206, 214, 226))
                center(art.thing(t if i >= stage else "check", 30), W - 29, 31 + i * 46)
            if tool == "shower":
                for i in range(5):
                    f = (now() * 5 + i * 13) % 50
                    pygame.draw.line(screen, (110, 190, 250), (x - 16 + i * 7, y + f - 4), (x - 17 + i * 7, y + f + 4), 2)
            center(art.thing(tool, 58), x, y + (2 * math.sin(now() * .5) if touching else 0) - (18 if tool == "shower" else 0))
            bits.draw()
            frame()
        sfx("match")
    win("puppy")
