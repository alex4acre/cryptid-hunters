"""Every picture in the game, drawn with shapes when it is first needed and then kept.

Shapes are drawn four times too big and shrunk, which makes the edges smooth.
"""
import math
import random
from functools import lru_cache

import pygame

from core import INK, RAINBOW, SUN, WHITE

BIG = 4
COLORS = {
    "orange": (246, 160, 74), "gray": (150, 156, 176), "black": (74, 68, 92), "white": (248, 246, 250),
    "cream": (250, 224, 178), "brown": (158, 110, 80), "pink": (255, 168, 204), "purple": (190, 150, 240),
    "blue": (128, 184, 246), "mint": (150, 228, 196), "green": (84, 200, 96), "yellow": (255, 214, 64),
    "red": (232, 66, 82), "teal": (40, 184, 190),
}
KINDS = ["tabby", "fluffy", "calico", "siamese", "tuxedo", "fold", "plain"]
FURS = ["orange", "gray", "white", "black", "cream", "brown", "pink", "purple", "blue", "mint"]
EYES = ["green", "blue", "yellow", "purple", "teal", "pink", "brown"]
CAPES = ["pink", "purple", "red", "blue", "yellow", "green", "teal", "orange"]
MASKS = ["band", "heart", "star", "none"]
PINK = (255, 150, 175)


def shade(c, by):
    return tuple(max(0, min(255, int(v + by))) for v in c[:3])


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


class Pen:
    """Draws in small-picture coordinates on a big picture."""

    def __init__(self, w, h, scale=1.0, top=0):
        self.size = (int(w * scale), int((h + top) * scale))
        self.k = scale * BIG
        self.top = top      # extra room above, for ears and hats
        self.s = pygame.Surface((self.size[0] * BIG, self.size[1] * BIG), pygame.SRCALPHA)
        self.s.fill((255, 255, 255, 0))

    def dot(self, c, x, y, r):
        pygame.draw.circle(self.s, c, (x * self.k, (y + self.top) * self.k), r * self.k)

    def oval(self, c, x, y, rx, ry):
        k = self.k
        y += self.top
        pygame.draw.ellipse(self.s, c, ((x - rx) * k, (y - ry) * k, 2 * rx * k, 2 * ry * k))

    def poly(self, c, *pts):
        pygame.draw.polygon(self.s, c, [(x * self.k, (y + self.top) * self.k) for x, y in pts])

    def box(self, c, x, y, w, h, r=0):
        k = self.k
        y += self.top
        pygame.draw.rect(self.s, c, (x * k, y * k, w * k, h * k), border_radius=int(r * k))

    def line(self, c, w, *pts):
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a, b) * self.k / max(1, w * self.k / 5)))
            for i in range(n + 1):
                self.dot(c, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, w / 2)

    def curve(self, c, w, a, b, d):
        """From a to d, pulled towards b."""
        pts = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * d[0],
                (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * d[1]) for t in [i / 12 for i in range(13)]]
        self.line(c, w, *pts)

    def done(self, edge=1.6):
        """The small picture, with a dark line around it."""
        big = self.s
        if edge:
            shape = pygame.mask.from_surface(big, 100).to_surface(setcolor=INK + (255,), unsetcolor=(0, 0, 0, 0))
            out = pygame.Surface(big.get_size(), pygame.SRCALPHA)
            r = edge * BIG
            for i in range(16):
                out.blit(shape, (r * math.cos(i * math.tau / 16), r * math.sin(i * math.tau / 16)))
            out.blit(big, (0, 0))
            big = out
        return pygame.transform.smoothscale(big, self.size).convert_alpha()


def star_pts(x, y, r, inner=.45, turn=-math.pi / 2):
    return [(x + math.cos(turn + i * math.pi / 5) * r * (1 if i % 2 == 0 else inner),
             y + math.sin(turn + i * math.pi / 5) * r * (1 if i % 2 == 0 else inner)) for i in range(10)]


def heart(p, c, x, y, r):
    p.dot(c, x - r * .48, y - r * .3, r * .55)
    p.dot(c, x + r * .48, y - r * .3, r * .55)
    p.poly(c, (x - r * .98, y - r * .08), (x + r * .98, y - r * .08), (x, y + r))


def face(p, x, y, eye, happy=False, gap=13, size=7.5, blink=False):
    """Two shiny eyes. eye is their color."""
    for side in (-1, 1):
        ex = x + side * gap
        if happy or blink:
            up = -5 if happy else 3
            p.curve(INK, 2.6, (ex - 6, y + 1), (ex, y + 1 + up * 2), (ex + 6, y + 1))
        else:
            p.oval(INK, ex, y, size, size * 1.15)
            p.oval(eye, ex, y + .8, size * .8, size * .92)
            p.oval(INK, ex, y + .6, size * .46, size * .68)
            p.dot(WHITE, ex - size * .25, y - size * .4, size * .3)
            p.dot(WHITE, ex + size * .3, y + size * .4, size * .14)


# ---------------------------------------------------------------- the hero

def draw_cat(p, look, pose="stand", step=0, hero=True):
    """In a 120 x 124 box, looking right. step 0-3 moves the legs and cape."""
    kind = look["kind"]
    fur = COLORS[look["fur"]]
    dark = shade(fur, -48) if sum(fur) > 330 else shade(fur, 40)
    light = mix(fur, WHITE, .62)
    points = mix(fur, (84, 58, 66), .72)
    belly = light
    ear = foot = tail = fur
    if kind == "siamese":
        ear = foot = tail = points
        belly = light
    if kind == "tuxedo":
        belly = foot = WHITE if sum(fur) < 690 else (120, 116, 140)
    swing = math.sin(step * math.pi / 2)
    jump = pose == "jump"
    happy = pose in ("cheer", "hug")

    # tail, behind everything
    wag = swing * 5
    thick = 15 if kind == "fluffy" else 9
    p.curve(tail, thick, (34, 100), (6, 104 + wag), (12 + wag, 66))
    if kind == "tabby":
        p.dot(dark, 12 + wag, 68, thick / 2)
        p.dot(dark, 11 + wag * .6, 84, thick / 2)
    if kind == "calico":
        p.dot(shade(fur, -60), 12 + wag, 68, thick / 2 + .5)
    if kind == "fluffy":
        p.dot(light, 12 + wag, 66, 8)
    if hero:        # cape
        cape = COLORS[look["cape"]]
        lift = 14 if jump else swing * 4
        p.poly(shade(cape, -30), (46, 72), (70, 74), (62, 108 - lift), (20, 112 - lift * 1.6), (10, 100 - lift * 1.8))
        p.poly(cape, (46, 72), (62, 74), (46, 108 - lift), (14, 104 - lift * 1.8))

    # legs
    if jump:
        legs = [(40, 108, -8, -2), (78, 104, 12, -6)]
    else:
        legs = [(47, 112, -swing * 7, -max(0, swing) * 4), (70, 112, swing * 7, -max(0, -swing) * 4)]
    for x, y, dx, dy in legs:
        p.line(fur, 13, (x, 98), (x + dx, y + dy))
        p.oval(foot, x + dx + 2, y + dy + 2, 9, 6)
    p.oval(fur, 59, 92, 24, 23)                       # body
    p.oval(belly, 64, 95, 14, 17)
    if kind == "fluffy":
        for i in range(5):
            p.oval(light, 48 + i * 6, 80 + (2 - abs(i - 2)) * 3, 6, 9)
    if kind == "tabby":
        for y in (84, 93, 102):
            p.line(dark, 3.4, (37, y), (45, y + 1))
    if kind == "calico":
        p.oval(shade(fur, -60), 44, 96, 7, 9)
    # arms
    if happy:
        arms = [((42, 84), (24, 62)), ((78, 84), (98, 62))]
    elif jump:
        arms = [((44, 86), (30, 92)), ((78, 84), (102, 68))]
    else:
        arms = [((42, 84), (36 - swing * 4, 98)), ((78, 84), (84 + swing * 4, 98))]
    for a, b in arms:
        p.line(fur, 11, a, b)
        p.dot(foot, *b, 6.5)

    # head
    hx, hy = 62, 44
    if kind == "fold":
        for s in (-1, 1):
            p.poly(ear, (hx + s * 10, hy - 28), (hx + s * 33, hy - 24), (hx + s * 36, hy - 6), (hx + s * 22, hy - 12))
    else:
        for s in (-1, 1):
            p.poly(ear, (hx + s * 8, hy - 24), (hx + s * 30, hy - 42), (hx + s * 35, hy - 8))
            p.poly(PINK, (hx + s * 15, hy - 24), (hx + s * 27, hy - 34), (hx + s * 30, hy - 14))
    if kind == "fluffy":
        for s in (-1, 1):
            p.poly(fur, (hx + s * 28, hy - 8), (hx + s * 46, hy + 6), (hx + s * 36, hy + 10),
                   (hx + s * 42, hy + 22), (hx + s * 20, hy + 26))
        p.poly(fur, (hx - 8, hy - 26), (hx - 3, hy - 38), (hx + 2, hy - 31), (hx + 8, hy - 38), (hx + 10, hy - 26))
    p.oval(fur, hx, hy, 37, 31)
    if kind == "fold":
        for s in (-1, 1):
            p.poly(dark, (hx + s * 14, hy - 27), (hx + s * 31, hy - 19), (hx + s * 32, hy - 8), (hx + s * 20, hy - 15))
    if kind == "tabby":
        for dx in (-9, 0, 9):
            p.line(dark, 4, (hx + dx, hy - 29 + abs(dx) * .2), (hx + dx * .7, hy - 19))
        for s in (-1, 1):
            p.line(dark, 3.2, (hx + s * 35, hy + 1), (hx + s * 27, hy + 3))
            p.line(dark, 3.2, (hx + s * 33, hy + 11), (hx + s * 26, hy + 11))
    if kind == "calico":
        p.oval(shade(fur, -60), hx - 17, hy - 11, 15, 14)
        p.oval(WHITE if sum(fur) < 690 else COLORS["orange"], hx + 22, hy - 14, 10, 9)
    if kind == "siamese":
        p.oval(points, hx + 1, hy + 9, 22, 18)
    if kind == "tuxedo":
        p.poly(belly, (hx - 5, hy - 10), (hx + 7, hy - 10), (hx + 14, hy + 10), (hx - 12, hy + 10))
    p.oval(points if kind == "siamese" else belly, hx + 1, hy + 15, 16, 11)

    # mask
    mask = look["mask"] if hero else "none"
    m = COLORS[look["cape"]]
    if mask != "none":
        m = shade(m, -16)
        if mask == "band":
            p.box(m, hx - 34, hy - 10, 69, 19, 8)
        for s in (-1, 1):
            x = hx + 1 + s * 14
            if mask == "band":
                p.oval(m, x, hy - 1, 16, 13)
            elif mask == "heart":
                heart(p, m, x, hy, 17)
            else:
                p.poly(m, *star_pts(x, hy - 1, 19, .62))
        if mask != "band":
            p.box(m, hx - 8, hy - 4, 18, 6, 2)
    if mask != "none" or kind == "siamese":
        if not happy:
            for s in (-1, 1):
                p.oval(WHITE, hx + 1 + s * 14, hy, 9.8, 10.8)
    if happy and mask != "none":
        for s in (-1, 1):
            p.oval(WHITE, hx + 1 + s * 14, hy, 9, 8)
    face(p, hx + 1, hy, COLORS[look["eyes"]], happy, 14, 8.4, pose == "blink")
    # nose, mouth, cheeks
    p.poly(PINK, (hx - 3, hy + 10), (hx + 5, hy + 10), (hx + 1, hy + 14))
    if happy or jump:
        p.oval((190, 60, 90), hx + 1, hy + 19, 6, 5)
        p.oval(PINK, hx + 1, hy + 21, 4, 2.6)
    else:
        p.curve(INK, 1.8, (hx - 6, hy + 16), (hx - 2, hy + 21), (hx + 1, hy + 15))
        p.curve(INK, 1.8, (hx + 1, hy + 15), (hx + 4, hy + 21), (hx + 8, hy + 16))
    for s in (-1, 1):
        p.oval(PINK, hx + 1 + s * 26, hy + 12, 5, 3.4)
        p.line(INK, 1, (hx + 1 + s * 24, hy + 15), (hx + 1 + s * 42, hy + 12))
        p.line(INK, 1, (hx + 1 + s * 24, hy + 18), (hx + 1 + s * 41, hy + 20))


@lru_cache(maxsize=256)
def _cat(look, pose, step, size, left, hero):
    p = Pen(120, 124, size / 134, 10)
    draw_cat(p, dict(look), pose, step, hero)
    image = p.done(1.6 if size > 40 else 1.2)
    return pygame.transform.flip(image, True, False) if left else image


def cat(look, pose="stand", step=0, size=56, left=False, hero=True):
    return _cat(tuple(sorted(look.items())), pose, step % 4, size, bool(left), hero)


# ---------------------------------------------------------------- friends

FRIENDS = {
    #           body            belly           ears     nose
    "duck": ((255, 222, 90), (255, 240, 170), None, "bill"),
    "puppy": ((214, 164, 110), (250, 232, 205), "flop", "snout"),
    "bear": ((160, 108, 76), (222, 184, 146), "round", "snout"),
    "bunny": ((250, 240, 246), (255, 214, 226), "long", "small"),
    "owl": ((150, 112, 160), (232, 212, 236), "tuft", "beak"),
    "rat": ((140, 138, 160), (214, 208, 222), "mouse", "rat"),
    "bird0": ((236, 82, 92), (255, 200, 190), None, "beak"), "bird1": ((255, 206, 70), (255, 240, 190), None, "beak"),
    "bird2": ((92, 200, 110), (214, 246, 200), None, "beak"), "bird3": ((92, 160, 246), (206, 230, 255), None, "beak"),
}
KITTEN = {"kind": "tabby", "fur": "cream", "eyes": "blue", "cape": "pink", "mask": "none"}


def draw_friend(p, kind, pose, step):
    body, belly, ears, nose = FRIENDS[kind]
    bird = nose in ("beak", "bill")
    happy, sad = pose == "cheer", pose == "sad"
    swing = math.sin(step * math.pi / 2)
    hx, hy = 60, 46
    if kind == "rat":
        p.curve((240, 160, 180), 4, (40, 106), (6, 116 + swing * 3), (10, 82 + swing * 6))
    for s in (-1, 1):       # feet
        c = (250, 150, 60) if bird else shade(body, -20)
        lift = max(0, s * swing) * 5
        p.oval(c, hx + s * 12 + swing * s * 3, 116 - lift, 10, 5.5)
    p.oval(body, hx, 94, 26, 23)
    p.oval(belly, hx + 2, 97, 17, 17)
    if kind == "owl":
        for x, y in ((52, 92), (62, 92), (72, 92), (57, 101), (67, 101)):
            p.curve(shade(belly, -50), 2, (x - 4, y), (x, y + 5), (x + 4, y))
    for s in (-1, 1):       # arms or wings
        up = happy or pose == "sing"
        end = (hx + s * 40, 68) if up else (hx + s * 28, 102)
        p.line(shade(body, -14), 13 if bird else 11, (hx + s * 21, 86), end)
    if ears == "round" or ears == "mouse":
        r = 12 if ears == "round" else 17
        for s in (-1, 1):
            p.dot(body, hx + s * 27, hy - 24, r)
            p.dot(PINK if ears == "mouse" else belly, hx + s * 27, hy - 23, r * .6)
    if ears == "long":
        for s in (-1, 1):
            p.oval(body, hx + s * 13, hy - 30, 9, 16)
            p.oval(PINK, hx + s * 13, hy - 28, 4.5, 11)
    if ears == "tuft":
        for s in (-1, 1):
            p.poly(shade(body, -30), (hx + s * 8, hy - 26), (hx + s * 33, hy - 40), (hx + s * 34, hy - 10))
    if bird and ears is None:
        for dx in (-6, 0, 6):
            p.line(body, 5, (hx, hy - 26), (hx + dx, hy - 38 + abs(dx) * .5))
    p.oval(body, hx, hy, 35, 31)
    if ears == "flop":
        for s in (-1, 1):
            p.oval(shade(body, -56), hx + s * 34, hy - 2, 10, 21)
        p.oval(belly, hx + 14, hy - 8, 13, 14)
    if kind == "owl":
        for s in (-1, 1):
            p.dot(belly, hx + s * 14, hy - 2, 16)
    if kind == "bear":
        p.poly(WHITE, (hx - 18, hy - 24), (hx - 24, hy - 46), (hx + 24, hy - 46), (hx + 18, hy - 24))   # cook's hat
        for dx in (-16, 0, 16):
            p.dot(WHITE, hx + dx, hy - 44 + abs(dx) * .1, 11 if dx else 13)
        p.line((205, 205, 220), 2, (hx - 18, hy - 26), (hx + 18, hy - 26))
    if kind == "rat":       # a burglar's mask and a striped shirt
        p.box((70, 62, 88), hx - 33, hy - 11, 66, 19, 8)
        for s in (-1, 1):
            p.oval(WHITE, hx + s * 13, hy - 1, 9.6, 10)
        for y in (88, 97, 106):
            p.line((70, 62, 88), 4, (hx - 20, y), (hx + 20, y))
    # nose
    if nose == "bill":
        p.oval((250, 150, 60), hx, hy + 13, 17, 7)
        p.line((205, 105, 40), 2, (hx - 14, hy + 13), (hx + 14, hy + 13))
    elif nose == "beak":
        p.poly((250, 160, 60), (hx - 8, hy + 6), (hx + 8, hy + 6), (hx, hy + (15 if pose != "sing" else 11)))
        if pose == "sing":
            p.oval((190, 60, 90), hx, hy + 17, 6, 6)
    else:
        p.oval(belly, hx, hy + 14, 15 if nose != "rat" else 12, 11)
        p.oval(PINK if nose in ("small", "rat") else INK, hx, hy + 8, 5.5 if nose != "small" else 3.5, 3.8)
        if happy:
            p.oval((190, 60, 90), hx, hy + 18, 6, 4.5)
        elif sad:
            p.curve(INK, 2, (hx - 6, hy + 21), (hx, hy + 14), (hx + 6, hy + 21))
        else:
            p.curve(INK, 2, (hx - 7, hy + 16), (hx, hy + 24), (hx + 7, hy + 16))
        if nose in ("rat", "small"):
            p.box(WHITE, hx - 3, hy + 19, 6, 5, 1)
    face(p, hx, hy - 1, (150, 100, 70) if kind != "rat" else (230, 90, 110), happy or pose == "sing", 13, 7.5)
    if sad:
        for s in (-1, 1):
            p.line(INK, 2.4, (hx + s * 20, hy - 9), (hx + s * 8, hy - 15))
        p.oval((120, 200, 250), hx + 20, hy + 13, 3.4, 5.5)
    for s in (-1, 1):
        p.oval(PINK, hx + s * 25, hy + 11, 5, 3.4)


@lru_cache(maxsize=256)
def friend(kind, pose="stand", step=0, size=56, left=False):
    if kind == "kitten":
        return cat(KITTEN, "cheer" if pose == "cheer" else "stand", step, size, left, hero=False)
    p = Pen(120, 124, size / 134, 10)
    draw_friend(p, kind, pose, step % 4)
    image = p.done(1.6 if size > 40 else 1.2)
    return pygame.transform.flip(image, True, False) if left else image


# ---------------------------------------------------------------- things

THINGS = ["apple", "fish", "flower", "yarn", "heart", "star", "ball", "moon"]


@lru_cache(maxsize=256)
def thing(kind, size=24, ghost=False):
    p = Pen(100, 100, size / 100)
    if kind == "apple":
        p.dot((232, 60, 70), 36, 58, 28), p.dot((232, 60, 70), 64, 58, 28), p.oval((232, 60, 70), 50, 72, 26, 20)
        p.line((120, 80, 50), 7, (50, 38), (55, 16)), p.oval((90, 190, 80), 70, 20, 16, 8)
        p.oval((255, 160, 160), 30, 48, 7, 11)
    elif kind == "fish":
        p.poly((60, 140, 220), (68, 50), (94, 24), (94, 76)), p.oval((90, 180, 245), 45, 50, 38, 26)
        p.dot(WHITE, 26, 43, 8), p.dot(INK, 24, 43, 4.5)
        for x in (46, 60):
            p.curve((60, 140, 220), 4, (x, 34), (x + 12, 50), (x, 66))
    elif kind == "flower":
        for i in range(6):
            p.dot((255, 130, 190), 50 + 25 * math.cos(i * math.pi / 3), 50 + 25 * math.sin(i * math.pi / 3), 19)
        p.dot(SUN, 50, 50, 16)
    elif kind == "yarn":
        c = (240, 120, 180)
        p.curve(c, 6, (60, 84), (92, 96), (94, 76)), p.dot(c, 48, 50, 36)
        for d in (-18, 0, 18):
            p.curve((200, 70, 140), 4, (24, 34 + d * .6), (48, 46 + d), (72, 66 + d * .5))
            p.curve((255, 180, 214), 3, (66, 24 + d * .5), (46, 46 + d * .7), (30, 72 + d * .3))
    elif kind == "heart":
        heart(p, (240, 70, 90), 50, 50, 38), p.oval((255, 170, 180), 34, 34, 8, 6)
    elif kind == "star":
        p.poly(SUN, *star_pts(50, 52, 46, .5)), p.oval((255, 244, 180), 42, 42, 8, 6)
    elif kind == "ball":
        p.dot((250, 250, 250), 50, 50, 38)
        for i, c in enumerate(((240, 80, 90), (70, 150, 240), (255, 205, 60))):
            a = i * math.tau / 3
            p.poly(c, (50, 50), (50 + 38 * math.cos(a), 50 + 38 * math.sin(a)),
                   (50 + 43 * math.cos(a + .5), 50 + 43 * math.sin(a + .5)), (50 + 38 * math.cos(a + 1), 50 + 38 * math.sin(a + 1)))
        p.dot(WHITE, 50, 50, 9)
    elif kind == "moon":
        p.dot((190, 170, 250), 50, 50, 40), p.dot((0, 0, 0, 0), 68, 40, 32)
    elif kind == "cherry":
        p.curve((90, 160, 70), 6, (50, 56), (52, 26), (70, 14)), p.dot((222, 40, 70), 48, 66, 24)
        p.dot((255, 170, 180), 40, 58, 6)
    elif kind == "check":
        p.dot((80, 200, 100), 50, 50, 44), p.line(WHITE, 13, (28, 52), (44, 68), (74, 34))
    elif kind == "cross":
        p.dot((235, 90, 90), 50, 50, 44), p.line(WHITE, 13, (33, 33), (67, 67)), p.line(WHITE, 13, (67, 33), (33, 67))
    elif kind == "lock":
        p.curve((170, 170, 190), 10, (30, 50), (32, 0), (50, 14)), p.curve((170, 170, 190), 10, (50, 14), (68, 0), (70, 50))
        p.box(SUN, 20, 46, 60, 44, 8), p.dot(INK, 50, 62, 7), p.line(INK, 6, (50, 62), (50, 76))
    elif kind == "note":
        p.oval(INK, 34, 76, 15, 11), p.line(INK, 7, (47, 74), (47, 18)), p.curve(INK, 8, (47, 18), (78, 24), (70, 48))
    elif kind == "sponge":
        p.box((255, 224, 100), 8, 22, 84, 58, 16)
        for x, y in ((28, 40), (52, 36), (74, 46), (36, 62), (62, 64)):
            p.oval((230, 180, 60), x, y, 6, 4.5)
    elif kind == "shower":
        p.curve((150, 160, 190), 12, (92, 6), (86, 40), (50, 38)), p.oval((190, 200, 225), 46, 50, 36, 15)
        for x in (24, 38, 53, 67):
            p.dot((90, 110, 150), x, 56, 3)
    elif kind == "towel":
        p.box((250, 130, 170), 8, 14, 84, 72, 10)
        for y in (30, 48, 66):
            p.line((255, 210, 226), 7, (14, y), (86, y))
    elif kind == "foam":
        for x, y, r in ((30, 58, 22), (58, 40, 26), (70, 66, 22), (44, 74, 20)):
            p.dot((220, 240, 255), x, y, r), p.dot(WHITE, x - 3, y - 3, r * .8)
    elif kind == "drop":
        p.dot((110, 190, 250), 50, 62, 28), p.poly((110, 190, 250), (25, 50), (75, 50), (50, 8)), p.oval(WHITE, 40, 60, 6, 9)
    elif kind == "pencil":
        p.poly((255, 200, 60), (22, 62), (66, 18), (84, 36), (40, 80)), p.poly((250, 226, 190), (22, 62), (40, 80), (12, 90))
        p.poly((250, 130, 160), (66, 18), (76, 8), (94, 26), (84, 36)), p.poly(INK, (16, 78), (24, 86), (12, 90))
    elif kind == "print":
        for x in (28, 50, 72):
            p.oval((150, 110, 90), x, 28, 9, 13)
        p.oval((150, 110, 90), 50, 66, 24, 20)
    elif kind == "sack":
        p.oval((170, 120, 80), 50, 62, 34, 32), p.poly((170, 120, 80), (36, 34), (64, 34), (76, 12), (24, 12))
        p.line((120, 80, 50), 6, (36, 34), (64, 34))
        for i, c in enumerate(RAINBOW[::2]):
            p.line(c, 6, (30 + i * 12, 14), (28 + i * 14, 2))
    image = p.done(0 if kind == "print" else max(1.2, size / 40))
    if ghost:
        shape = pygame.mask.from_surface(image, 100).to_surface(setcolor=(60, 40, 80, 110), unsetcolor=(0, 0, 0, 0))
        return shape.convert_alpha()
    return image


CUPS = {"pink": (250, 130, 175), "blue": (90, 165, 240), "yellow": (250, 200, 60), "purple": (170, 110, 225)}
FROSTS = {"white": (255, 250, 240), "pink": (255, 160, 200), "brown": (130, 82, 60), "mint": (140, 225, 185)}
TOPS = ["cherry", "star", "heart", "flower"]


@lru_cache(maxsize=256)
def cupcake(cup=None, frost=None, top=None, size=80):
    p = Pen(100, 120, size / 120)
    if cup:
        c = CUPS[cup]
        p.oval((226, 170, 110), 50, 66, 33, 14)
        p.poly(c, (18, 66), (82, 66), (72, 112), (28, 112))
        for x in (30, 44, 58, 72):
            p.line(shade(c, -45), 3, (x, 70), (50 + (x - 50) * .72, 109))
    if frost:
        c = FROSTS[frost]
        for x, y, rx, ry in ((50, 60, 38, 13), (50, 47, 28, 12), (50, 36, 17, 10)):
            p.oval(shade(c, -28), x, y + 2, rx, ry), p.oval(c, x, y - 1, rx - 1, ry - 1)
    image = p.done(1.6)
    if top:
        t = thing(top, int(size * .36))
        image.blit(t, (image.get_width() / 2 - t.get_width() / 2, size * .04))
    return image


@lru_cache(maxsize=16)
def pancake(n, total=4):
    """n is its size, 0 the smallest."""
    w = 62 + n * 26
    top = [(255, 236, 120), (232, 70, 96), (110, 90, 210), (120, 72, 50)][n]
    p = Pen(w, 26)
    p.box((206, 134, 66), 2, 5, w - 4, 19, 9), p.box((250, 200, 116), 2, 2, w - 4, 15, 8)
    p.oval(top, w / 2, 8, w / 2 - 9, 5.5)
    for i in range(2 + n):
        x = w * (i + 1) / (3 + n)
        p.line(top, 7, (x, 9), (x, 13 + (i * 5 + n) % 7))
    return p.done(1.5)


# ---------------------------------------------------------------- places on the map

@lru_cache(maxsize=16)
def place(kind, scale=1):
    """A 100 x 100 picture that stands behind its spot on the path."""
    p = Pen(100, 96, scale, 4)
    wood, roof = (190, 130, 86), (236, 96, 110)

    def door(x, y, c=(130, 84, 62)):
        p.box(c, x - 8, y - 22, 16, 23, 7), p.dot(SUN, x + 4, y - 10, 1.8)

    if kind == "home":
        p.box((255, 236, 196), 20, 42, 60, 52, 3)
        p.poly(roof, (12, 46), (24, 14), (36, 30), (64, 30), (76, 14), (88, 46)), p.poly(PINK, (22, 38), (26, 24), (34, 36))
        p.poly(PINK, (78, 38), (74, 24), (66, 36))
        door(50, 94), heart(p, WHITE, 50, 58, 7)
        for x in (31, 69):
            p.box((140, 210, 250), x - 7, 60, 14, 14, 3)
    elif kind == "park":
        p.box((150, 100, 70), 44, 54, 12, 40, 3)
        for x, y, r in ((30, 42, 22), (70, 42, 22), (50, 28, 25), (50, 52, 20)):
            p.dot((90, 190, 92), x, y, r)
        for x, y in ((28, 38), (50, 22), (70, 40), (46, 50), (62, 56)):
            p.dot((235, 60, 70), x, y, 5)
    elif kind == "roofs":
        for x, w, h, c in ((6, 28, 56, (250, 190, 120)), (36, 30, 78, (150, 190, 246)), (68, 28, 48, (240, 160, 190))):
            p.box(c, x, 94 - h, w, h, 2), p.box(shade(c, -50), x - 2, 90 - h, w + 4, 8, 3)
            for yy in range(94 - h + 12, 84, 17):
                p.box((255, 246, 180), x + 5, yy, 7, 9, 1), p.box((255, 246, 180), x + w - 12, yy, 7, 9, 1)
    elif kind == "bath":
        for x, y, r in ((30, 40, 12), (50, 30, 16), (72, 40, 13), (60, 14, 7), (84, 20, 5), (22, 20, 5)):
            p.dot((205, 235, 255), x, y, r), p.dot(WHITE, x - r * .3, y - r * .3, r * .35)
        p.box((120, 190, 240), 8, 46, 84, 10, 5), p.poly((150, 212, 250), (12, 54), (88, 54), (78, 86), (22, 86))
        p.dot(SUN, 26, 89, 5), p.dot(SUN, 74, 89, 5)
    elif kind == "pancakes":
        p.box((255, 224, 170), 18, 50, 64, 44, 3)
        for i, (w, y) in enumerate(((84, 40), (74, 28), (62, 16))):
            p.box((206, 134, 66), 50 - w / 2, y + 3, w, 11, 5), p.box((250, 200, 116), 50 - w / 2, y, w, 10, 5)
        p.box((255, 240, 130), 41, 8, 18, 10, 2), door(50, 94)
        for x in (30, 70):
            p.box((140, 210, 250), x - 6, 62, 12, 12, 3)
    elif kind == "song":
        p.curve(wood, 13, (50, 94), (44, 60), (52, 40)), p.line(wood, 7, (48, 62), (18, 46)), p.line(wood, 7, (49, 56), (82, 42))
        for x, y, r in ((22, 28, 17), (50, 20, 20), (78, 26, 17)):
            p.dot((70, 176, 130), x, y, r)
        for i, (x, y) in enumerate(((14, 40), (32, 45), (68, 41), (86, 34))):
            c = FRIENDS[f"bird{i}"][0]
            p.oval(c, x, y, 7, 6.5), p.dot(INK, x + 2, y - 2, 1.4), p.poly(SUN, (x + 6, y - 2), (x + 11, y), (x + 6, y + 2))
    elif kind == "memory":
        p.box((150, 104, 80), 26, 30, 48, 64, 8), p.dot((90, 170, 110), 28, 26, 18), p.dot((90, 170, 110), 72, 26, 18)
        p.dot((110, 190, 120), 50, 18, 20), p.dot((70, 50, 60), 50, 46, 10), p.dot(WHITE, 46, 45, 3.5), p.dot(WHITE, 54, 45, 3.5)
        p.dot(INK, 46, 45, 1.8), p.dot(INK, 54, 45, 1.8), door(50, 94)
        for x, a in ((14, -3), (86, 3)):
            p.box(WHITE, x - 9, 68, 18, 25, 3), heart(p, (240, 70, 90), x, 80, 6)
    elif kind == "bakery":
        p.poly((250, 130, 175), (16, 52), (84, 52), (76, 94), (24, 94))
        for x in (30, 70):
            p.line((210, 90, 140), 3, (x, 56), (50 + (x - 50) * .85, 92))
        for y, w in ((48, 44), (35, 34), (22, 22)):
            p.oval((230, 210, 220), 50, y + 2, w, 12), p.oval((255, 250, 252), 50, y - 1, w - 1, 11)
        p.dot((222, 40, 70), 50, 9, 8), door(50, 94)
        for i, (x, y) in enumerate(((30, 46), (44, 36), (62, 44), (56, 24), (72, 48), (38, 25))):
            p.dot(RAINBOW[i], x, y, 2.4)
    elif kind == "rat":
        c = (255, 208, 80)
        p.poly(c, (4, 94), (96, 94), (96, 48), (84, 22)), p.poly((255, 226, 130), (4, 94), (84, 22), (88, 40), (14, 94))
        for x, y, r in ((76, 58, 8), (30, 85, 5), (86, 82, 6)):
            p.dot((224, 160, 50), x, y, r)
        p.box((90, 66, 90), 46, 66, 20, 28, 10), p.dot(SUN, 61, 82, 2)
    return p.done(1.7)


def rainbow(colors, w, h, band):
    return _rainbow(tuple(colors), w, h, band)


@lru_cache(maxsize=32)
def _rainbow(colors, w, h, band):
    """An arch. colors has a color, or None for a missing piece, from the outside in."""
    p = Pen(w, h)
    for i, c in enumerate(colors + ("hole",)):
        k = i * band
        p.oval((255, 255, 255, 0) if c == "hole" else c or (226, 232, 244), w / 2, h, w / 2 - 1 - k, h - 1 - k)
    return p.done(0)


def pieces(helped):
    return [RAINBOW[i] if i in helped else None for i in range(7)]


@lru_cache(maxsize=8)
def meadow(seed=1, sky=(170, 226, 255), grass=(136, 214, 116), horizon=90, size=(480, 270)):
    """A sky with clouds and a green field."""
    r = random.Random(seed)
    w, h = size
    s = pygame.Surface(size)
    for y in range(horizon):
        s.fill(mix(sky, WHITE, .55 * y / horizon), (0, y, w, 1))
    for i in range(w // 110):
        p = Pen(80, 34)
        for x, y, q in ((20, 22, 11), (38, 15, 14), (57, 21, 12)):
            p.dot(WHITE, x, y, q)
        s.blit(p.done(0), (i * 110 + r.randrange(50), r.randrange(4, 34)))
    for i in range(w // 80 + 2):
        pygame.draw.ellipse(s, mix(grass, (150, 220, 190), .5), (i * 80 - 60 + r.randrange(30), horizon - 22 - r.randrange(14), 170, 90))
    s.fill(grass, (0, horizon, w, h - horizon))
    for _ in range(w // 5):
        x, y = r.randrange(w), r.randrange(horizon + 6, h)
        c = shade(grass, r.choice((-16, 14)))
        pygame.draw.line(s, c, (x, y), (x + 2, y - 4))
        pygame.draw.line(s, c, (x + 4, y), (x + 3, y - 4))
        if r.random() < .22:
            pygame.draw.circle(s, r.choice((WHITE, (255, 190, 220), (255, 236, 130))), (x, y), 2)
    return s.convert()
