"""Make the cupcake in the picture: a cup, frosting, and something on top."""
import math
import random

import pygame

import art
import core
from core import INK, SUN, W, H, center, controls, feet, frame, now, panel, say, screen, sfx

from .common import hero, praise, win

PARTS = [("bake_cup", list(art.CUPS)), ("bake_frost", list(art.FROSTS)), ("bake_top", art.TOPS)]


def shop():
    s = pygame.Surface((W, H))
    s.fill((255, 218, 232))
    for x in range(0, W, 60):
        s.fill((255, 232, 241), (x, 0, 30, 170))
    for i in range(12):     # an awning
        c = (250, 130, 175) if i % 2 else (255, 255, 255)
        pygame.draw.rect(s, c, (i * 40, 0, 40, 14))
        pygame.draw.circle(s, c, (i * 40 + 20, 14), 20)
    s.fill((226, 170, 130), (0, 172, W, 98))
    s.fill((244, 196, 156), (0, 172, W, 9))
    s.fill(INK, (0, 170, W, 2))
    return s.convert()


def tile(step, value, size):
    if step == 0:
        return art.cupcake(cup=value, size=size)
    if step == 1:
        return art.cupcake(cup=None, frost=value, size=size)
    return art.thing(value, int(size * .7))


def play(level):
    bg = shop()
    guests = random.sample(["duck", "puppy", "owl", "bird0", "bear", "kitten"], 3)
    many = (2, 3, 4)[level - 1]
    say("how_bakery")
    for g, guest in enumerate(guests):
        want = [random.choice(values) for _, values in PARTS]
        made = [None, None, None]
        bits = core.Bits()
        for step, (line, values) in enumerate(PARTS):
            others = random.sample([v for v in values if v != want[step]], many - 1)
            options = others + [want[step]]
            random.shuffle(options)
            say(line, wait=g == 0 and step == 0)
            at = misses = idle = 0
            shake = 0
            while made[step] is None:
                idle += 1
                shake -= 1
                move = controls.pressed("right") - controls.pressed("left")
                if move:
                    at = (at + move) % many
                    sfx("move")
                if controls.pressed("a") and shake <= 0:
                    if options[at] == want[step]:
                        made[step] = options[at]
                        sfx("plop")
                        bits.burst(240, 110, n=16)
                    else:
                        misses += 1
                        shake = 24
                        sfx("oops")
                        say("almost")
                counter(bg, guest, g, want, made, step, bits)
                for i, o in enumerate(options):
                    x = 240 + (i - (many - 1) / 2) * 84
                    good = o == want[step] and (misses or idle > 420)
                    y = 222 - (6 * abs(math.sin(now() * .12)) if good else 0)
                    wob = 6 * math.sin(shake * 1.3) if shake > 0 and i == at else 0
                    panel((x - 35 + wob, y - 33, 70, 64), (255, 250, 220) if i == at else (240, 226, 236),
                          SUN if i == at else INK, 12, 4 if i == at else 2)
                    center(tile(step, o, 58), x + wob, y - (8 if step == 0 else -6 if step == 1 else 0))
                core.button("A", 240 + (at - (many - 1) / 2) * 84 + 32, 252)
                frame()
        sfx("match")
        praise()
        bits.burst(240, 100, n=40, speed=5)
        for t in range(80):     # it goes to the guest
            counter(bg, guest, g, want, made, 3, bits, min(1, t / 40))
            frame()
    win("bunny")


def counter(bg, guest, g, want, made, step, bits, give=0.0):
    screen.blit(bg, (0, 0))
    happy = give >= 1
    feet(art.friend(guest, "cheer" if happy else "stand", now() // 8 if happy else 0, 92), 62, 174)
    feet(hero("cheer" if give else "stand", now() // 8 if give else 0, 84, True), 430, 174)
    feet(art.friend("bunny", "cheer" if give else "stand", now() // 8 if give else 0, 66, True), 366, 172)
    if not happy:       # what the guest is thinking of
        for x, y, r in ((101, 100, 4), (110, 88, 6)):
            pygame.draw.circle(screen, INK, (x, y), r + 2)
            pygame.draw.circle(screen, core.WHITE, (x, y), r)
        panel((112, 34, 84, 92), core.WHITE, INK, 20)
        center(art.cupcake(*want, size=78), 154, 80)
        if step < 3:        # look here
            core.arrow(207 + 2 * math.sin(now() * .15), (97, 72, 52)[step], -1, 0, size=9)
    x, y = 270 + (110 - 270) * give, 172 - 40 * math.sin(give * math.pi) - 10 * give
    pygame.draw.ellipse(screen, INK, (222, 160, 96, 18))
    pygame.draw.ellipse(screen, core.WHITE, (224, 162, 92, 14))
    if any(made):
        feet(art.cupcake(*made, size=92), x, y)
    for i in range(3):
        center(art.thing("heart", 20, i >= g + happy), W / 2 + (i - 1) * 24, 16)
    bits.draw()
