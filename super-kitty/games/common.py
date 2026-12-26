import math
import random

import pygame

import art
import core
from core import W, feet, frame, now, screen, sfx, state


def hero(pose="stand", step=0, size=56, left=False):
    if pose == "stand" and now() % 210 < 7:
        pose = "blink"
    return art.cat(state["look"], pose, step, size, left)


def praise():
    core.say(random.choice(("good1", "good2", "good3")))


def win(who):
    """The friend says thank you."""
    sfx("win")
    bits = core.Bits()
    bg = screen.copy()
    # everything a bit paler behind the two of them, made once
    veil = bg.copy()
    veil.fill((255, 244, 214))
    veil.set_alpha(150)
    bg.blit(veil, (0, 0))
    core.say(random.choice(("good1", "good2", "good3")), "thanks")
    age = 0
    while age < 90 or core.talking():
        screen.blit(bg, (0, 0))
        hop = abs(math.sin(age * .12))
        feet(hero("cheer", age // 8, 130), 170, 246 - hop * 22)
        feet(art.friend(who, "cheer", age // 8, 118, True), 310, 246 - abs(math.sin(age * .12 + 1)) * 22)
        if age % 16 == 0 and age < 140:
            bits.burst(random.randrange(60, W - 60), random.randrange(40, 130), n=22, speed=4)
        bits.draw()
        frame(False)
        age += 1
        if age > 90 and core.controls.pressed("a"):
            break


def pointer(x, y, size=34):
    """Her paw, to show what is chosen."""
    fur = art.COLORS[state["look"]["fur"]]
    y += 3 * math.sin(now() * .12)
    x, y, r = int(x), int(y), size // 2
    pygame.draw.circle(screen, core.INK, (x, y), r + 2)
    pygame.draw.circle(screen, fur, (x, y), r)
    pygame.draw.circle(screen, art.PINK, (x, y + r // 4), r // 2)
    for dx in (-1, 0, 1):
        pygame.draw.circle(screen, art.PINK, (x + dx * r // 2, y - r // 2 + abs(dx) * 2), max(2, r // 5))
