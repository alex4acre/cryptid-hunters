"""The tower game: move the pancakes to the star plate, never a big one on a smaller one."""
import math

import pygame

import art
import core
from core import INK, SUN, W, H, center, controls, feet, frame, now, say, screen, sfx

from .common import hero, pointer, praise, win

PLATES = (92, 240, 388)
BASE = 214


def best_move(plates, n, goal=2):
    """The first move of the shortest way, for the hint."""
    where = [next(i for i, p in enumerate(plates) if k in p) for k in range(n)]
    target = goal
    move = None
    for k in reversed(range(n)):
        if where[k] != target:
            move = (where[k], target)
            target = 3 - where[k] - target
    return move


def kitchen():
    s = pygame.Surface((W, H))
    s.fill((255, 226, 178))
    for x in range(0, W, 48):
        s.fill((255, 236, 200), (x, 0, 24, 180))
    s.fill((214, 142, 92), (0, 196, W, 74))
    s.fill((232, 166, 112), (0, 196, W, 10))
    s.fill(INK, (0, 194, W, 2))
    pygame.draw.rect(s, INK, (188, 14, 104, 64), border_radius=8)
    pygame.draw.rect(s, (170, 226, 255), (192, 18, 96, 56), border_radius=6)
    pygame.draw.circle(s, SUN, (262, 38), 11)
    s.fill(INK, (238, 18, 4, 56))
    for i, x in enumerate(PLATES):
        pygame.draw.ellipse(s, INK, (x - 73, BASE - 8, 146, 28))
        pygame.draw.ellipse(s, (255, 244, 190) if i == 2 else (240, 246, 255), (x - 71, BASE - 6, 142, 23))
        pygame.draw.ellipse(s, SUN if i == 2 else (190, 206, 232), (x - 56, BASE - 3, 112, 15), 3)
    s.blit(art.thing("star", 34), (PLATES[2] - 17, 234))
    return s.convert()


def play(level):
    bg = kitchen()
    say("how_pancakes")
    rounds = {1: (2, 3), 2: (3,), 3: (4,)}[level]
    for r, n in enumerate(rounds):
        if r:
            say("pan_more")
        one_round(bg, n)
        if r + 1 < len(rounds):
            sfx("match")
    win("bear")


def one_round(bg, n):
    plates = [list(reversed(range(n))), [], []]
    at, held, came = 0, None, 0
    hx, hy, shake, idle, wrong = PLATES[0] * 1.0, 60.0, 0, 0, 0
    fall = 0
    bits = core.Bits()
    done = 0
    while done < 40:
        idle += 1
        shake -= 1
        move = controls.pressed("right") - controls.pressed("left")
        if done:
            done += 1
        elif move:
            at = max(0, min(2, at + move))
            sfx("move")
            idle = min(idle, 200)
        elif controls.pressed("a"):
            pile = plates[at]
            if held is None:
                if pile:
                    held, came = pile.pop(), at
                    hy = BASE - 12 - len(pile) * 21
                    sfx("pick")
                    idle = 0
                else:
                    sfx("oops")
            elif not pile or pile[-1] > held:
                pile.append(held)
                fall = 10
                sfx("plop")
                bits.burst(PLATES[at], BASE - len(pile) * 21, [(255, 255, 255), SUN], 8, 2)
                held = None
                idle = 0
                if len(plates[2]) == n:
                    done = 1
                    praise()
            else:
                shake = 24
                wrong += 1
                sfx("oops")
                say("pan_big")
        hx += (PLATES[at] - hx) * .3
        hy += ((62 if held is not None else 84) - hy) * .25
        fall = max(0, fall - 1)

        screen.blit(bg, (0, 0))
        feet(art.friend("bear", "cheer" if done else "stand", now() // 10 if done else 0, 84, True), 448, 196)
        feet(hero("cheer" if done else "stand", now() // 10 if done else 0, 84), 34, 200)
        for i, pile in enumerate(plates):
            for j, k in enumerate(pile):
                up = fall * 2 if i == at and j == len(pile) - 1 else 0
                center(art.pancake(k), PLATES[i], BASE - 8 - j * 21 - up)
        # Hints: straight away in the smallest game, else after waiting or missing
        if not done and (idle > (100 if n == 2 else 420) or wrong >= 2 and idle > 90):
            if held is None:
                m = best_move(plates, n)
                target = m[0] if m else at
            else:
                back = [list(p) for p in plates]
                back[came].append(held)
                m = best_move(back, n)
                target = m[1] if m and m[0] == came else came
            tall = BASE - 34 - len(plates[target]) * 21
            core.arrow(PLATES[target], min(tall, 150) - 6 + 5 * math.sin(now() * .15), 0, 1, (90, 220, 110), 16)
        wob = 7 * math.sin(shake * 1.3) if shake > 0 else 0
        if held is not None:
            center(art.pancake(held), hx + wob, hy + 22)
        pointer(hx + wob, hy)
        if not done:
            core.button("A", hx + 34, hy - 6)
        bits.draw()
        frame()
