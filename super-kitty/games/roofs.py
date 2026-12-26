"""Run and jump over the roofs to a stuck kitten. Awnings bounce her back up, so she can't fall."""
import math
import random

import pygame

import art
import core
from core import INK, W, center, controls, feet, frame, now, say, screen, sfx

from .common import hero, win

SPEED, UP, PULL = 2.3, -6.1, .3


def build(level):
    r = random.Random(level * 13)
    roofs, x = [(0, 190, 190)], 190
    for i in range((5, 7, 9)[level - 1]):
        gap = (44, 54, 62)[level - 1] + r.randrange(10)
        x += gap
        w = r.randrange(130, 190)
        roofs.append((x, max(130, min(205, roofs[-1][1] + r.choice((-28, -16, 18, 26)))), w))
        x += w
    roofs[-1] = (roofs[-1][0], roofs[-1][1], 260)
    return roofs, roofs[-1][0] + 260


def picture(roofs, width):
    """All the houses side by side, drawn once."""
    s = pygame.Surface((width, 170))
    s.fill((255, 0, 255))
    r = random.Random(3)
    colors = [(250, 190, 130), (150, 190, 246), (240, 160, 190), (170, 215, 160), (206, 176, 240)]
    for i, (x, y, w) in enumerate(roofs):
        c, y = colors[i % 5], y - 100
        pygame.draw.rect(s, INK, (x, y, w, 200))
        pygame.draw.rect(s, c, (x + 2, y + 2, w - 4, 200))
        for wx in range(x + 18, x + w - 26, 36):
            for wy in range(y + 34, 170, 42):
                pygame.draw.rect(s, INK, (wx - 2, wy - 2, 22, 26), border_radius=3)
                pygame.draw.rect(s, r.choice(((255, 244, 170), (190, 226, 250))), (wx, wy, 18, 22), border_radius=2)
        pygame.draw.rect(s, INK, (x - 4, y, w + 8, 16), border_radius=5)
        pygame.draw.rect(s, art.shade(c, -56), (x - 2, y + 2, w + 4, 12), border_radius=4)
        pygame.draw.rect(s, art.shade(c, -30), (x, y + 3, w, 3))
        if i + 1 < len(roofs):      # the bouncy awning
            a, b = x + w, roofs[i + 1][0]
            for j, sx in enumerate(range(a, b, 9)):
                pygame.draw.rect(s, ((250, 90, 110), (255, 255, 255))[j % 2], (sx, 146, min(9, b - sx), 14))
            pygame.draw.rect(s, INK, (a, 144, b - a, 17), 2)
    s = s.convert()
    s.set_colorkey((255, 0, 255), pygame.RLEACCEL)
    return s


def play(level):
    roofs, width = build(level)
    town = picture(roofs, width)
    bg = art.meadow(21, (255, 190, 170), (180, 160, 214), 190).copy()
    stars = [[x + w * k, y - 26, False] for x, y, w in roofs[1:-1] for k in (.3, .7)]
    stars += [[(a[0] + a[2] + b[0]) / 2, min(a[1], b[1]) - 66, False] for a, b in zip(roofs, roofs[1:])]
    x, y, vy, left, ground, coyote, walk = 50.0, 190.0, 0.0, False, True, 0, 0
    rat, cam, want_jump, idle = 170.0, 0.0, 0, 0
    kitten = width - 90
    bits = core.Bits()
    count = 0
    say("how_roofs")

    def top(at, half=0):
        for rx, ry, w in roofs:
            if rx - half <= at <= rx + w + half:
                return ry
        return None

    while x < kitten - 40 or not ground:
        dx = controls.x
        want_jump = 8 if controls.pressed("a") or controls.pressed("up") else want_jump - 1
        idle = 0 if dx or want_jump > 0 else idle + 1
        nx = max(16, min(width - 16, x + dx * SPEED))
        wall = top(nx, 8)
        if wall is None or y <= wall + 7:       # small steps up are fine, walls are not
            x = nx
        left = dx < 0 if dx else left
        walk = walk + 1 if dx else 0
        coyote = 9 if ground else coyote - 1
        if want_jump > 0 and coyote > 0:
            vy, ground, want_jump, coyote = UP, False, 0, 0
            sfx("jump")
        vy = min(7, vy + PULL)


        old, y = y, y + vy
        floor = top(x, 8)
        ground = False
        if floor is not None and vy >= 0 and old <= floor + 8 and y >= floor:
            y, vy, ground = floor, 0, True
        elif y > 246:
            low = min(ry for rx, ry, w in roofs if abs(rx - x) < 80 or abs(rx + w - x) < 80)
            y, vy = 246, -math.sqrt(2 * PULL * (246 - low + 46))
            sfx("bounce")
            bits.burst(x, 240, [(255, 255, 255), (250, 90, 110)], 10, 3)
        for s in stars:
            if not s[2] and math.hypot(s[0] - x, s[1] - y + 24) < 30:
                s[2] = True
                count += 1
                sfx("pick")
                bits.burst(s[0], s[1], [core.SUN, core.WHITE], 8, 2.5)
        if rat - x < 130 and rat < width + 60:
            rat += SPEED * 1.15
        cam += (max(0, min(width - W, x - 170)) - cam) * .12
        ox = int(cam)

        screen.blit(bg, (0, 0))
        for i in range(5):      # far away houses move slower
            fx = i * 130 - (ox * .35) % 130
            pygame.draw.rect(screen, (214, 160, 196), (fx, 130 + (i * 37) % 30, 80, 120))
        screen.blit(town, (-ox, 100))
        for s in stars:
            if not s[2] and -20 < s[0] - ox < W + 20:
                center(art.thing("star", 24), s[0] - ox, s[1] + 3 * math.sin(now() * .08 + s[0]))
        end = roofs[-1][1]
        feet(art.friend("kitten", "cheer" if x > kitten - 170 else "stand", now() // 10, 46, True), kitten - ox, end + 2)
        if rat < width + 60:
            ry = top(rat)
            up = abs(math.sin(rat * .06)) * 7
            if ry is None and rat < width:
                for a, b in zip(roofs, roofs[1:]):
                    if a[0] + a[2] < rat < b[0]:
                        t = (rat - a[0] - a[2]) / (b[0] - a[0] - a[2])
                        ry, up = a[1] + (b[1] - a[1]) * t, 34 * math.sin(t * math.pi)
            feet(art.friend("rat", "stand", now() // 4, 46), rat - ox, (ry or end) - up)
        feet(hero("stand" if ground else "jump", walk // 5, 62, left), x - ox, y + 3)
        bits.draw(ox)
        center(art.thing("star", 28), 24, 22)
        center(core.text(str(count), 32), 54, 23)
        if x < 260 or idle > 200:
            core.button("A", x - ox, y - 76)
            core.arrow(x - ox + 32, y - 76, 1, 0)
        frame()
    win("kitten")
