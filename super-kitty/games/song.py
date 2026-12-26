"""Four birds sing, and she sings it back by pushing the stick at them."""
import math
import random

import pygame

import art
import core
from core import W, center, controls, feet, frame, now, say, screen, sfx

from .common import hero, praise, win

WAYS = ["left", "up", "right", "down"]
AT = [(100, 150), (240, 86), (380, 150), (240, 252)]


def tree():
    s = art.meadow(31, (190, 230, 255), (134, 206, 150), 200).copy()
    wood = (150, 104, 80)
    for a, b, w in (((100, 160), (0, 176), 14), ((380, 160), (480, 176), 14), ((150, 92), (330, 92), 11)):
        pygame.draw.line(s, core.INK, a, b, w + 4)
        pygame.draw.line(s, wood, a, b, w)
    for x, y in ((14, 130), (466, 130), (40, 196), (446, 196), (150, 80), (334, 80)):
        for dx, dy, r in ((-14, 4, 17), (12, 4, 17), (0, -10, 19)):
            pygame.draw.circle(s, (92, 186, 120), (x + dx, y + dy), r)
    return s.convert()


def play(level):
    bg = tree()
    rounds = {1: (1, 2, 2, 3), 2: (2, 3, 3, 4), 3: (3, 4, 4, 5)}[level]
    notes = []
    bits = core.Bits()
    glow = [0] * 4
    done = 0
    cheer = 0

    def sing(i):
        sfx(f"bird{i}", .8)
        glow[i] = 28
        x, y = AT[i]
        notes.append([x + 24, y - 50, 40])

    def draw(mine=False, hint=None):
        nonlocal cheer
        screen.blit(bg, (0, 0))
        for i, (x, y) in enumerate(AT):
            on = glow[i] > 0
            glow[i] -= 1
            if on:
                pygame.draw.circle(screen, art.mix(art.FRIENDS[f"bird{i}"][0], (255, 255, 255), .55), (x, y - 32), 46)
            feet(art.friend(f"bird{i}", "sing" if on else "stand", 0, 80 if on else 64), x, y + (0 if i != 3 else 6))
            if mine:
                dx, dy = ((-1, 0), (0, -1), (1, 0), (0, 1))[i]
                if hint is None or hint == i:
                    big = 13 + 3 * math.sin(now() * .2) if hint == i else 10
                    core.arrow(240 + dx * 62, 160 + dy * (46 if dy < 0 else 34), dx, dy, art.FRIENDS[f"bird{i}"][0], big)
        cheer -= 1
        feet(hero("cheer" if cheer > 0 else "stand", now() // 8 if cheer > 0 else 0, 70), 240, 192)
        for n in notes:
            n[1] -= .8
            n[2] -= 1
            center(art.thing("note", 22), n[0] + 4 * math.sin(n[2] * .3), n[1])
        notes[:] = [n for n in notes if n[2] > 0]
        for i in range(len(rounds)):
            center(art.thing("star", 24, i >= done), W / 2 + (i - (len(rounds) - 1) / 2) * 28, 15)
        bits.draw()
        frame()

    def wait(n):
        for _ in range(n):
            draw()

    def listen(tune, slow=0):
        while core.talking():
            draw()
        wait(12)
        for i in tune:
            sing(i)
            wait(42 + slow)

    say("how_song")
    for length in rounds:
        tune = [random.randrange(4)]
        while len(tune) < length:
            tune.append(random.choice([i for i in range(4) if i != tune[-1]]))
        listen(tune)
        if done == 0:
            say("song_you")
        at = misses = idle = 0
        while at < length:
            idle += 1
            hint = tune[at] if misses > 1 or idle > 360 else None
            draw(True, hint)
            hit = next((i for i, w in enumerate(WAYS) if controls.pressed(w)), None)
            if hit is None:
                if controls.pressed("a"):       # hear it again
                    at = idle = 0
                    listen(tune)
                continue
            sing(hit)
            idle = 0
            if hit == tune[at]:
                at += 1
            else:
                misses += 1
                at = 0
                wait(30)
                sfx("oops")
                say("song_again")
                listen(tune, 14)
        done += 1
        cheer = 60
        wait(26)
        sfx("match")
        bits.burst(240, 110, n=30, speed=5)
        if done < len(rounds):
            praise()
        wait(40)
    win("bird1")
