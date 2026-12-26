"""Find the pairs. Owl's cards show things she knows."""
import math
import random

import pygame

import art
import core
from core import INK, SUN, W, H, center, controls, feet, frame, now, say, screen, sfx

from .common import hero, praise, win


def card(kind, w, h):
    p = art.Pen(w, h)
    if kind:
        p.box((255, 252, 244), 2, 2, w - 4, h - 4, 9)
    else:
        p.box((150, 110, 214), 2, 2, w - 4, h - 4, 9)
        p.box((186, 150, 240), 7, 7, w - 14, h - 14, 6)
    s = p.done()
    t = art.thing(kind or "print", int(min(w, h) * (.74 if kind else .5)))
    s.blit(t, (w / 2 - t.get_width() / 2, h / 2 - t.get_height() / 2))
    return s


def library():
    s = pygame.Surface((W, H))
    s.fill((196, 226, 206))
    r = random.Random(2)
    for y in (0, 74, 148):
        x = 0
        while x < W:
            w, h = r.randrange(9, 16), r.randrange(40, 58)
            pygame.draw.rect(s, art.mix(r.choice(core.RAINBOW), (196, 226, 206), .68), (x, y + 64 - h, w - 1, h), border_radius=2)
            x += w
        s.fill((170, 196, 172), (0, y + 64, W, 8))
    s.fill((206, 160, 120), (0, 226, W, 44))
    s.fill((180, 132, 96), (0, 224, W, 3))
    return s.convert()


def play(level):
    pairs, across = ((3, 3), (4, 4), (6, 4))[level - 1]
    deck = random.sample(art.THINGS, pairs) * 2
    random.shuffle(deck)
    down = len(deck) // across
    h = 88 if down == 2 else 72
    w = 74 if down == 2 else 62
    gx, gy = w + 12, h + 10
    x0, y0 = 240 - (across - 1) * gx / 2, 122 - (down - 1) * gy / 2
    where = [(x0 + i % across * gx, y0 + i // across * gy) for i in range(len(deck))]
    faces, back = {k: card(k, w, h) for k in set(deck)}, card(None, w, h)
    thin = {}
    for k, image in list(faces.items()) + [(None, back)]:       # turning over, made before
        thin[k] = [pygame.transform.smoothscale(image, (max(4, int(w * q)), h)) for q in (.12, .45, .8)] + [image]
    turn = [0.0] * len(deck)        # 0 is face down, 1 is face up
    up, matched, seen = [], set(), set()
    at, wait, misses, happy, idle = 0, 0, 0, 0, 0
    bits, bg = core.Bits(), library()
    say("how_memory")
    while len(matched) < len(deck) or wait:
        happy -= 1
        idle += 1
        dx = controls.pressed("right") - controls.pressed("left")
        dy = controls.pressed("down") - controls.pressed("up")
        if dx or dy:
            row, col = divmod(at, across)
            at = (row + dy) % down * across + (col + dx) % across
            sfx("move")
        if wait:
            wait -= 1
            if wait == 0:
                a, b = up
                if deck[a] == deck[b]:
                    matched |= {a, b}
                    sfx("match")
                    happy, misses = 50, 0
                    for i in up:
                        bits.burst(*where[i], n=16)
                    praise() if len(matched) < len(deck) else None
                else:
                    misses += 1
                    sfx("flip")
                    if misses == 1:
                        say("almost")
                up = []
        elif controls.pressed("a") and at not in up and at not in matched:
            sfx("flip")
            up.append(at)
            seen.add(at)
            idle = 0
            if len(up) == 2:
                wait = 60
        screen.blit(bg, (0, 0))
        feet(hero("cheer" if happy > 0 else "stand", now() // 8 if happy > 0 else 0, 84), 42, 262)
        feet(art.friend("owl", "cheer" if happy > 0 else "stand", now() // 8 if happy > 0 else 0, 80, True), 440, 262)
        # After a few misses the other half of a pair wiggles
        hint = None
        if len(up) == 1 and (misses >= 3 or idle > 400):
            hint = next(i for i, k in enumerate(deck) if k == deck[up[0]] and i != up[0])
        for i, (x, y) in enumerate(where):
            goal = 1 if i in up or i in matched else 0
            turn[i] += max(-.12, min(.12, goal - turn[i]))
            q = abs(turn[i] * 2 - 1)
            image = thin[deck[i] if turn[i] >= .5 else None][min(3, int(q * 3.99))]
            if i == at:
                pygame.draw.rect(screen, INK, (x - w / 2 - 6, y - h / 2 - 6, w + 12, h + 12), border_radius=14)
                pygame.draw.rect(screen, SUN, (x - w / 2 - 4, y - h / 2 - 4, w + 8, h + 8), border_radius=13)
            center(image, x + (3 * math.sin(now() * .6) if i == hint else 0), y - (3 if i in matched else 0))
        x, y = where[at]
        if not wait:
            core.button("A", x + w / 2 - 2, y + h / 2 - 2)
        bits.draw()
        frame()
    win("owl")
