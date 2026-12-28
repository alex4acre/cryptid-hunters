"""Every picture in the game, drawn with shapes. Each is made once and kept."""
import functools
import math

import pygame

INK = (38, 26, 30)
WOOD, WOOD_D, WOOD_L = (150, 92, 50), (104, 60, 34), (190, 128, 74)
RED_W, RED_D, RED_L = (132, 58, 40), (90, 36, 28), (170, 86, 60)
BRASS, BRASS_D, BRASS_L = (214, 168, 62), (156, 112, 36), (250, 220, 130)
SILVER, SILVER_D, SILVER_L = (176, 184, 196), (112, 120, 136), (232, 238, 244)
IRON, IRON_L = (52, 54, 62), (96, 100, 112)
CREAM, WHITE = (244, 232, 204), (250, 250, 246)
BLUE, BLUE_D = (66, 108, 190), (36, 60, 130)
SKIN, SKIN_D = (240, 188, 152), (212, 148, 116)
HAIR = (246, 246, 240)


class Pen:
    """Draws on a grid that's 48 wide, at any size."""

    def __init__(self, w, h, s):
        self.s = s
        self.surface = pygame.Surface((round(w * s), round(h * s)), pygame.SRCALPHA)

    def _n(self, *values):
        return [round(v * self.s) for v in values]

    def rect(self, color, x, y, w, h, r=0, line=0):
        x1, y1, x2, y2 = self._n(x, y, x + w, y + h)
        pygame.draw.rect(self.surface, color, (x1, y1, max(1, x2 - x1), max(1, y2 - y1)),
                         max(1, round(line * self.s)) if line else 0, border_radius=round(r * self.s))

    def box(self, color, x, y, w, h, r=0):
        """With an outline."""
        self.rect(INK, x - 1, y - 1, w + 2, h + 2, r + 1 if r else 0)
        self.rect(color, x, y, w, h, r)

    def oval(self, color, x, y, w, h, line=0):
        x1, y1, x2, y2 = self._n(x, y, x + w, y + h)
        pygame.draw.ellipse(self.surface, color, (x1, y1, max(1, x2 - x1), max(1, y2 - y1)),
                            max(1, round(line * self.s)) if line else 0)

    def ball(self, color, x, y, w, h):
        self.oval(INK, x - 1, y - 1, w + 2, h + 2)
        self.oval(color, x, y, w, h)

    def poly(self, color, *points):
        pts = [self._n(*p) for p in points]
        pygame.draw.polygon(self.surface, color, pts)
        pygame.draw.polygon(self.surface, INK, pts, max(1, round(self.s)))

    def line(self, color, x1, y1, x2, y2, w=1):
        pygame.draw.line(self.surface, color, self._n(x1, y1), self._n(x2, y2), max(1, round(w * self.s)))


# ---- things in the shop, all 48 x 48 ----

def dial(p, x, y, r, face=CREAM):
    p.ball(face, x - r, y - r, r * 2, r * 2)
    for i in range(12):
        a = i * math.pi / 6
        p.rect(INK, x + math.sin(a) * r * .78 - .4, y + math.cos(a) * r * .78 - .4, .9, .9)
    p.line(INK, x, y, x, y - r * .65, 1)
    p.line(INK, x, y, x + r * .45, y + r * .2, 1)


def clock_mantel(p):
    p.box(WOOD_D, 5, 38, 38, 5)
    p.box(WOOD, 8, 14, 32, 24)
    p.box(WOOD_L, 6, 10, 36, 4)
    for x in (9, 35):
        p.rect(WOOD_L, x, 16, 4, 21)
    dial(p, 24, 26, 9)


def clock_gingerbread(p):
    p.poly(WOOD_D, (24, 1), (32, 8), (40, 10), (38, 40), (10, 40), (8, 10), (16, 8))
    p.box(WOOD, 13, 12, 22, 27)
    p.box(WOOD_L, 6, 40, 36, 5)
    dial(p, 24, 20, 7)
    p.box((70, 90, 90), 16, 29, 16, 9)
    p.ball(BRASS, 21, 30, 6, 6)
    p.oval(WOOD_L, 21, 4, 6, 5)


def clock_crystal(p):
    p.box(BRASS, 9, 40, 30, 5)
    p.box(BRASS, 9, 9, 30, 4)
    p.box((176, 214, 220), 12, 13, 24, 27)
    p.rect(BRASS_L, 11, 13, 3, 27)
    p.rect(BRASS_L, 34, 13, 3, 27)
    dial(p, 24, 22, 7, WHITE)
    p.line(BRASS_D, 24, 30, 24, 34)
    p.ball(SILVER_L, 21, 32, 6, 7)
    p.ball(BRASS_L, 20, 2, 8, 6)


def clock_cuckoo(p):
    p.poly(WOOD_D, (24, 2), (45, 18), (40, 21), (8, 21), (3, 18))
    p.box(WOOD, 11, 18, 26, 16)
    p.box((60, 34, 26), 20, 9, 8, 8)
    p.ball((90, 160, 220), 21, 10, 6, 5)
    p.poly((240, 160, 50), (27, 12), (31, 13), (27, 14))
    dial(p, 24, 26, 6)
    for x in (4, 38):
        p.ball((86, 140, 66), x, 22, 6, 9)
    for x, y in ((17, 41), (30, 38)):
        p.line(BRASS, x + 1.5, 35, x + 1.5, y)
        p.box(WOOD_D, x, y, 3, 6)


def clock_quartz(p):
    p.box((190, 130, 90), 8, 12, 32, 30, 4)
    p.box((206, 150, 108), 5, 40, 38, 4)
    dial(p, 24, 26, 10, WHITE)
    for x, y in ((10, 14), (35, 14), (10, 35), (35, 35)):
        p.rect(BRASS_L, x, y, 3, 3)
    p.rect((60, 60, 66), 20, 32, 8, 2)


def clock_grandfather(p):
    p.box(WOOD_D, 13, 41, 22, 6)
    p.box(WOOD, 16, 17, 16, 24)
    p.box(WOOD, 13, 5, 22, 13)
    p.poly(WOOD_D, (12, 5), (18, 1), (24, 4), (30, 1), (36, 5))
    dial(p, 24, 11, 5, SILVER_L)
    p.box((54, 40, 40), 18, 19, 12, 20)
    p.line(BRASS, 24, 20, 24, 33)
    p.ball(BRASS_L, 21.5, 31, 5, 5)
    for x in (19, 27):
        p.rect(BRASS, x, 23, 2, 6)


def _typewriter(p, body, light, y=0):
    p.box(WHITE, 13, 3 + y, 22, 13)
    for i in range(3):
        p.rect((150, 150, 160), 16, 6 + i * 3 + y, 14 - i * 3, 1)
    p.box(IRON_L, 5, 15 + y, 38, 5, 2)
    p.poly(body, (9, 20 + y), (39, 20 + y), (44, 40 + y), (4, 40 + y))
    p.rect(light, 13, 22 + y, 22, 3)
    for row in range(3):
        for i in range(7):
            p.oval(CREAM, 10 + i * 4 - row * .5, 27 + row * 4 + y, 3, 3)


def typewriter(p):
    _typewriter(p, IRON, IRON_L, 2)


def typewriter_teal(p):
    _typewriter(p, (74, 142, 140), (130, 196, 190), 2)


def typewriter_big(p):
    _typewriter(p, (40, 42, 48), BRASS, 3)
    p.box(BRASS, 40, 12, 5, 4)


def skillet(p):
    p.box(IRON, 26, 21, 21, 6, 3)
    p.ball(IRON, 3, 9, 30, 30)
    p.oval(IRON_L, 6, 12, 24, 24)
    p.oval((40, 42, 48), 7, 13, 22, 22)
    p.oval((200, 206, 214), 41, 22.5, 3, 3)
    p.line(IRON_L, 12, 20, 16, 16, 1.5)


def lamp_oil(p):
    p.box(BRASS_D, 14, 42, 20, 4, 2)
    p.box((150, 206, 212), 21, 34, 6, 8)
    p.ball((150, 206, 212), 12, 24, 24, 13)
    p.oval((214, 240, 240), 16, 26, 7, 5)
    p.box(BRASS, 19, 20, 10, 4)
    p.poly((226, 240, 240), (20, 20), (17, 13), (21, 2), (27, 2), (31, 13), (28, 20))
    p.oval((255, 190, 70), 22, 11, 4, 8)


def lamp_stained(p):
    p.box((92, 74, 48), 15, 42, 18, 4, 2)
    p.box((92, 74, 48), 22, 22, 4, 20)
    p.poly((70, 150, 90), (18, 4), (30, 4), (44, 24), (4, 24))
    colors = ((214, 70, 70), (240, 180, 60), (80, 120, 200), (230, 120, 60), (170, 90, 180))
    for i, c in enumerate(colors):
        p.poly(c, (7 + i * 7, 23), (10 + i * 6, 13), (13.5 + i * 7, 23))
    p.box(BRASS, 20, 1, 8, 3)


def _vase(p, main, dark, light):
    p.poly(main, (17, 4), (31, 4), (28, 11), (37, 21), (36, 32), (29, 44), (19, 44), (12, 32), (11, 21), (20, 11))
    p.rect(dark, 18, 6, 12, 2)
    p.rect(dark, 20, 40, 8, 2)
    p.oval(light, 15, 18, 4, 9)


def vase_blue(p):
    p.oval(INK, 5, 12, 14, 16, 2)
    p.oval(INK, 29, 12, 14, 16, 2)
    _vase(p, (78, 122, 178), (52, 84, 134), (140, 180, 220))
    p.ball((150, 100, 60), 21, 20, 8, 12)
    for y in (23, 26, 29):
        p.line(WOOD_D, 22, y, 28, y)
    p.line((90, 150, 90), 20, 20, 14, 30, 2)


def vase_china(p):
    _vase(p, WHITE, BLUE, (220, 230, 244))
    for x, y in ((19, 17), (27, 17), (15, 24), (23, 24), (31, 24), (19, 31), (27, 31)):
        p.ball(BLUE_D, x - 1, y, 4, 5)


def vase_ming(p):
    p.poly(WHITE, (16, 2), (32, 2), (27, 10), (27, 16), (35, 24), (32, 36), (29, 46), (19, 46), (16, 36), (13, 24), (21, 16), (21, 10))
    p.rect(BLUE, 19, 4, 10, 2)
    p.rect(BLUE, 20, 42, 8, 2)
    p.poly((120, 156, 214), (15, 32), (20, 23), (24, 29), (28, 21), (33, 32))
    p.oval(BLUE_D, 26, 33, 4, 3)
    p.line(BLUE_D, 18, 35, 23, 35)


def cookie_jar(p):
    p.oval(INK, 5, 19, 12, 14, 2)
    p.oval(INK, 31, 19, 12, 14, 2)
    p.ball((132, 104, 62), 10, 13, 28, 32)
    p.oval((106, 146, 84), 12, 30, 24, 13)
    p.ball((106, 146, 84), 12, 8, 24, 9)
    p.ball((132, 104, 62), 20, 3, 8, 6)
    for x, y in ((19, 24), (25, 21), (26, 28)):
        p.oval(CREAM, x, y, 6, 5)
        p.oval(BRASS, x + 2, y + 1.5, 2, 2)


def _candle(p, x, main, light, height=0):
    p.box(CREAM, x - 2, 4 + height, 4, 12)
    p.oval((255, 180, 60), x - 1.5, 0 + height, 3, 5)
    p.box(main, x - 7, 16 + height, 14, 3, 1)
    p.box(main, x - 2, 19 + height, 4, 22 - height)
    p.ball(light, x - 4, 25 + height / 2, 8, 6)
    p.box(main, x - 8, 41, 16, 4, 1)


def candlesticks(p):
    _candle(p, 13, BRASS, BRASS_L)
    _candle(p, 35, BRASS, BRASS_L)


def candlesticks_black(p):
    _candle(p, 9, IRON, BRASS)
    _candle(p, 39, IRON, BRASS, 8)
    _candle(p, 24, IRON, BRASS, 4)


def candlestick_silver(p):
    _candle(p, 24, SILVER_D, SILVER)
    p.rect((80, 76, 84), 18, 42, 6, 2)


def _pot(p, x, y, s, main, light):
    p.oval(INK, x + 17 * s, y + 6 * s, 11 * s, 14 * s, 2)
    p.poly(main, (x + 4 * s, y + 18 * s), (x - 4 * s, y + 6 * s), (x - 1 * s, y + 5 * s), (x + 7 * s, y + 10 * s))
    p.ball(main, x, y + 6 * s, 22 * s, 18 * s)
    p.oval(light, x + 4 * s, y + 9 * s, 6 * s, 6 * s)
    p.ball(light, x + 5 * s, y + 3 * s, 12 * s, 5 * s)
    p.ball(main, x + 9 * s, y, 4 * s, 4 * s)
    p.box(main, x + 6 * s, y + 23 * s, 10 * s, 3 * s)


def _tea(p, main, dark, light):
    p.ball(dark, 1, 36, 46, 9)
    p.oval(light, 5, 38, 38, 4)
    _pot(p, 7, 10, 1, main, light)
    _pot(p, 31, 26, .55, main, light)


def tea_set(p):
    _tea(p, SILVER, SILVER_D, SILVER_L)


def tea_set_brass(p):
    _tea(p, BRASS, BRASS_D, BRASS_L)


def teapot_pewter(p):
    _pot(p, 8, 8, 1.35, (138, 142, 150), (184, 188, 196))
    p.oval(WOOD_D, 32, 17, 13, 17, 3)


def camera_box(p):
    p.box(IRON, 10, 14, 26, 28, 2)
    p.rect(IRON_L, 12, 16, 22, 3)
    p.ball(SILVER, 16, 22, 14, 14)
    p.ball((40, 60, 90), 19, 25, 8, 8)
    p.oval(WHITE, 21, 27, 2, 2)
    p.box(RED_W, 16, 8, 14, 3, 1)
    p.box(SILVER, 37, 26, 5, 4, 1)


def camera(p):
    p.box(SILVER, 4, 14, 40, 8, 2)
    p.box(IRON, 4, 20, 40, 18, 2)
    p.box(SILVER_L, 8, 10, 8, 4)
    p.box(SILVER_L, 34, 10, 6, 4)
    p.box((60, 80, 110), 19, 15, 8, 4)
    p.ball(SILVER_L, 15, 20, 18, 18)
    p.ball((40, 60, 90), 19, 24, 10, 10)
    p.oval(WHITE, 21, 26, 3, 3)
    p.oval((210, 50, 50), 35, 24, 4, 4)


def record_player(p):
    p.poly((178, 70, 62), (6, 4), (42, 4), (44, 20), (4, 20))
    p.rect(CREAM, 9, 7, 30, 10)
    p.box((178, 70, 62), 4, 22, 40, 20, 2)
    p.ball(IRON, 8, 24, 24, 14)
    p.ball(CREAM, 17, 29, 6, 4)
    p.line(SILVER_L, 38, 26, 26, 31, 2)
    p.ball(BRASS, 36, 34, 5, 5)


def radio(p):
    p.box((176, 112, 66), 5, 10, 38, 33, 8)
    p.box((226, 196, 140), 9, 15, 18, 18, 3)
    for y in (18, 22, 26, 30):
        p.line(WOOD_D, 10, y, 26, y)
    p.ball(CREAM, 30, 15, 10, 10)
    p.line((200, 50, 50), 35, 20, 38, 17)
    p.box((60, 60, 70), 29, 29, 12, 3)
    p.rect((100, 230, 130), 31, 30, 3, 1)
    for x in (13, 24, 35):
        p.ball(BRASS_L, x - 2, 36, 5, 5)


def phone_wall(p):
    p.box((226, 212, 176), 11, 8, 26, 35, 5)
    p.box((206, 190, 152), 6, 3, 36, 8, 4)
    p.ball(WHITE, 15, 17, 18, 18)
    p.oval(IRON_L, 17, 19, 14, 14, 3)
    p.oval((226, 212, 176), 21, 23, 6, 6)
    p.line(INK, 37, 12, 44, 44, 1)


def phone(p):
    p.ball(IRON, 9, 34, 30, 10)
    p.poly(IRON, (20, 15), (28, 15), (34, 38), (14, 38))
    p.box(IRON, 5, 8, 38, 5, 2)
    p.ball(IRON, 2, 8, 9, 10)
    p.ball(IRON, 37, 8, 9, 10)
    p.ball(CREAM, 17, 25, 14, 14)
    p.oval(IRON_L, 19, 27, 10, 10, 2)
    p.line(IRON_L, 10, 9.5, 36, 9.5)


def lunch_box(p):
    p.oval(INK, 16, 4, 16, 14, 2)
    p.box((236, 110, 130), 5, 12, 38, 30, 3)
    p.box((250, 226, 150), 9, 16, 30, 22, 2)
    p.ball((220, 50, 60), 18, 20, 12, 13)
    p.poly((90, 170, 80), (17, 21), (24, 24), (31, 21), (24, 18))
    for x, y in ((21, 25), (26, 26), (23, 29)):
        p.rect(BRASS_L, x, y, 1.2, 1.2)
    p.box(SILVER, 12, 11, 4, 4)
    p.box(SILVER, 32, 11, 4, 4)


def jack_box(p):
    p.ball((150, 160, 190), 9, 5, 12, 14)
    p.ball((150, 160, 190), 27, 5, 12, 14)
    p.ball((172, 182, 210), 15, 4, 18, 17)
    p.box(WHITE, 17, 0, 14, 5, 2)
    p.oval(INK, 19, 10, 2, 3)
    p.oval(INK, 27, 10, 2, 3)
    p.line((172, 182, 210), 24, 14, 24, 24, 4)
    p.box((214, 64, 58), 9, 24, 30, 21)
    p.box((248, 204, 80), 13, 28, 22, 13)
    p.ball(BLUE, 19, 29, 10, 10)
    p.line(SILVER, 40, 34, 45, 30, 2)


def toy_tea(p):
    p.box((250, 210, 220), 3, 10, 42, 34, 2)
    p.box((206, 96, 126), 6, 13, 36, 28, 1)
    for x, y in ((8, 15), (29, 15), (8, 29), (29, 29)):
        p.ball(WHITE, x, y, 11, 11)
        p.oval((230, 90, 110), x + 3.5, y + 3.5, 4, 4)
    _pot(p, 19, 20, .5, (120, 180, 220), WHITE)


def tin_boat(p):
    p.poly((214, 64, 58), (2, 26), (38, 26), (46, 20), (42, 36), (8, 36))
    p.box((248, 204, 80), 10, 18, 22, 8, 3)
    for x in (13, 19, 25):
        p.ball((150, 214, 234), x, 20, 4, 4)
    p.poly(BLUE, (4, 26), (2, 12), (10, 12), (14, 26))
    p.poly(BLUE, (16, 30), (34, 30), (28, 41), (10, 41))
    p.oval(WHITE, 36, 27, 4, 4)


def rocking_horse(p):
    p.oval((200, 70, 60), 3, 18, 42, 28, 3)
    p.surface.fill((0, 0, 0, 0), (0, 0, round(48 * p.s), round(37 * p.s)))
    for x in (13, 31):
        p.box(WHITE, x, 28, 4, 13)
    p.ball(WHITE, 10, 18, 27, 14)
    p.poly(WHITE, (30, 22), (31, 8), (38, 5), (46, 14), (43, 18), (38, 15), (37, 26))
    p.poly((190, 130, 70), (30, 20), (28, 9), (36, 4), (33, 14))
    p.box(BLUE, 18, 16, 11, 8, 2)
    p.oval(INK, 38, 9, 2, 2)
    p.line((190, 130, 70), 11, 22, 5, 31, 3)


def doll(p):
    p.poly((230, 150, 180), (18, 24), (30, 24), (38, 42), (10, 42))
    p.box(SKIN, 10, 26, 7, 4, 2)
    p.box(SKIN, 31, 26, 7, 4, 2)
    p.ball((214, 150, 70), 13, 3, 22, 21)
    p.ball((252, 220, 200), 15, 6, 18, 18)
    p.oval((70, 110, 180), 18, 13, 3, 4)
    p.oval((70, 110, 180), 27, 13, 3, 4)
    p.oval((240, 150, 150), 16, 18, 3, 2)
    p.oval((240, 150, 150), 29, 18, 3, 2)
    p.rect((210, 60, 70), 23, 19, 3, 1.2)
    p.poly(BLUE, (24, 5), (17, 1), (17, 8))
    p.poly(BLUE, (24, 5), (31, 1), (31, 8))


def figurine(p):
    p.ball(WHITE, 10, 40, 28, 6)
    p.poly((200, 214, 236), (17, 22), (28, 22), (32, 42), (13, 42))
    p.ball((250, 226, 210), 14, 5, 18, 17)
    p.poly((226, 190, 120), (13, 13), (15, 4), (30, 3), (33, 13), (24, 8))
    p.oval(INK, 18, 13, 2.4, 4)
    p.oval(INK, 26, 13, 2.4, 4)
    p.ball((178, 128, 84), 28, 28, 10, 13)
    p.ball((178, 128, 84), 28, 21, 10, 9)
    p.oval(INK, 31, 24, 1.4, 1.4)
    p.oval(INK, 34, 24, 1.4, 1.4)


def crock(p):
    p.box((190, 180, 160), 11, 9, 26, 35, 6)
    p.box((206, 198, 180), 9, 6, 30, 5, 2)
    p.rect((160, 150, 132), 33, 13, 3, 28)
    p.poly(BLUE_D, (24, 17), (28, 23), (24, 29), (20, 23))
    p.rect(BLUE_D, 16, 32, 16, 2)
    p.rect(BLUE_D, 18, 36, 12, 2)


def glass_pink(p):
    pink, light = (240, 156, 176), (255, 210, 220)
    p.poly(pink, (4, 14), (44, 14), (34, 32), (14, 32))
    p.box(pink, 21, 32, 6, 6)
    p.box(pink, 13, 38, 22, 5, 2)
    p.oval(light, 5, 11, 38, 7)
    for x in (14, 21, 28):
        p.line(light, x, 20, x + 2, 29, 1.5)


def _drawers(p, x, y, w, h, n, main, dark):
    p.box(main, x, y, w, h)
    each = h / n
    for i in range(n):
        p.rect(dark, x + 2, y + i * each + 1.5, w - 4, each - 2.5, line=1)
        for hx in (x + w * .25, x + w * .7):
            p.rect(BRASS_L, hx, y + i * each + each / 2 - .5, 3, 1.6)


def dresser(p):
    p.poly(WOOD_D, (8, 12), (14, 5), (24, 1), (34, 5), (40, 12))
    _drawers(p, 6, 13, 36, 30, 4, WOOD, WOOD_D)
    p.box(WOOD_L, 4, 11, 40, 3)
    p.box(WOOD_D, 7, 43, 5, 4)
    p.box(WOOD_D, 36, 43, 5, 4)


def dresser_red(p):
    p.poly(RED_D, (5, 34), (11, 34), (8, 46), (4, 46))
    p.poly(RED_D, (43, 34), (37, 34), (40, 46), (44, 46))
    _drawers(p, 4, 14, 40, 22, 3, RED_W, RED_D)
    p.box(RED_L, 2, 11, 44, 3)


def highboy(p):
    _drawers(p, 9, 6, 30, 22, 4, WOOD, WOOD_D)
    _drawers(p, 6, 28, 36, 12, 2, WOOD, WOOD_D)
    p.poly(WOOD_D, (7, 6), (15, 1), (22, 4), (26, 4), (33, 1), (41, 6))
    p.box(WOOD_D, 7, 40, 4, 7)
    p.box(WOOD_D, 37, 40, 4, 7)


def victrola(p):
    p.poly(RED_L, (9, 1), (39, 1), (41, 9), (7, 9))
    p.box(RED_W, 7, 9, 34, 34)
    p.box((206, 170, 110), 11, 14, 26, 10)
    for x in (16, 21, 26, 31):
        p.line(RED_D, x, 14, x, 23, 1.5)
    for x in (11, 25):
        p.box(RED_L, x, 27, 12, 13)
    p.line(SILVER, 41, 20, 46, 20, 2)
    p.line(SILVER, 46, 20, 46, 27, 2)
    p.box(RED_D, 8, 43, 4, 4)
    p.box(RED_D, 36, 43, 4, 4)


def trunk(p):
    p.box((108, 122, 116), 3, 9, 42, 20, 10)
    p.box((108, 122, 116), 3, 22, 42, 22)
    for y in (13, 26, 38):
        p.rect(WOOD_L, 3, y, 42, 3)
    for x in (9, 35):
        p.rect(WOOD_D, x, 9, 4, 35)
    p.box(BRASS, 20, 21, 8, 8, 1)
    p.oval(INK, 23, 24, 2, 3)


def piano(p):
    p.box(WOOD_D, 4, 5, 40, 22)
    p.box(WOOD, 7, 8, 34, 11)
    p.box(WHITE, 17, 9, 14, 8)
    p.line(INK, 19, 12, 29, 12)
    p.line(INK, 19, 14.5, 29, 14.5)
    p.box(WHITE, 3, 25, 42, 6)
    for i in range(10):
        p.rect(INK, 5 + i * 4, 25, 2, 3.4)
    p.box(WOOD, 5, 31, 38, 10)
    p.box(WOOD_D, 4, 32, 4, 14)
    p.box(WOOD_D, 40, 32, 4, 14)
    p.rect(BRASS, 21, 40, 2, 4)
    p.rect(BRASS, 25, 40, 2, 4)


@functools.lru_cache(maxsize=None)
def item(name, s=1):
    p = Pen(48, 48, s)
    globals()[name](p)
    return p.surface.convert_alpha()


# ---- the dealer ----

SHIRT, SHIRT_D = (72, 116, 108), (50, 84, 80)
STRAP = (178, 58, 50)


def _glasses(p, x, y, gap=0):
    """Big 80s ones: wide, square and drooping, with a bar on top."""
    for side in (-1, 1):
        cx = x + side * 7.2
        p.poly((206, 226, 226), (cx - 6, y - 5), (cx + 6, y - 5), (cx + 5.4, y + 4), (cx + 2, y + 6.5),
               (cx - 2, y + 6.5), (cx - 5.4, y + 4))
        for i in range(2):
            p.line(BRASS_D, cx - 6, y - 5 + i, cx + 6, y - 5 + i, 1)
    p.line(BRASS_D, x - 3, y - 4, x + 3, y - 4, 1.4)
    p.line(BRASS_D, x - 2, y - 1, x + 2, y - 1, 1)


@functools.lru_cache(maxsize=None)
def dealer(mood="calm", s=1.0, arms="down"):
    """From the front, 60 x 72: head, belly and apron. The counter hides his legs."""
    p = Pen(60, 72, s)
    p.poly(SHIRT, (18, 34), (42, 34), (54, 42), (57, 71), (3, 71), (6, 42))         # shoulders and belly
    p.oval(SHIRT, 5, 40, 50, 40)
    for x, lean in ((19, -2), (37, 2)):
        p.poly(STRAP, (x, 35), (x + 4, 35), (x + 4 + lean, 71), (x + lean, 71))
        p.rect(BRASS_L, x + lean / 2, 50, 4, 2)
    p.poly(WHITE, (24, 34), (36, 34), (30, 41))
    p.poly((190, 60, 60), (30, 38), (23, 34.5), (23, 41.5))                         # bow tie
    p.poly((190, 60, 60), (30, 38), (37, 34.5), (37, 41.5))
    if arms == "up":
        for x1, x2 in ((8, 3), (52, 57)):
            p.line(INK, x1, 48, x2, 28, 10)
            p.line(SHIRT, x1, 48, x2, 28, 8)
            p.ball(SKIN, x2 - 4, 20, 9, 9)
    else:
        for x in (1, 48):
            p.ball(SHIRT_D, x, 43, 11, 24)
            p.ball(SKIN, x + 1, 61, 9, 9)
    # hair: a white ring round the back, puffing out over the ears
    for x in (9, 38):
        p.ball(HAIR, x, 12, 13, 16)
    p.ball(HAIR, 8, 18, 9, 11)
    p.ball(HAIR, 43, 18, 9, 11)
    p.ball(SKIN, 14, 2, 32, 36)                                                     # a round, bald head
    p.oval(SKIN, 16, 24, 28, 14)
    p.oval((255, 226, 200), 22, 4, 10, 6)                                           # the shine
    for x in (14, 41):
        p.oval(HAIR, x, 16, 5, 9)
    for x in (18, 36):
        p.oval((240, 150, 130), x, 25, 6, 4)
    _glasses(p, 30, 18)
    brow = {"calm": 0, "happy": -2, "sad": 1, "wow": -3}[mood]
    for side in (-1, 1):
        p.line(HAIR, 30 + side * 3, 11 + brow + (1 if mood == "sad" else 0) * -2, 30 + side * 11, 11 + brow + (2 if mood == "sad" else 0), 2.4)
        look = 1.2 if mood != "happy" else 0
        if mood == "happy":
            p.line(INK, 30 + side * 7 - 2.5, 18.5, 30 + side * 7, 16.5, 1.2)
            p.line(INK, 30 + side * 7, 16.5, 30 + side * 7 + 2.5, 18.5, 1.2)
        else:
            r = 3 if mood == "wow" else 2.4
            p.oval(INK, 30 + side * 7 - r / 2, 18 - r / 2 + look * .3, r, r + .6)
    p.ball(SKIN_D, 26, 20, 8, 7)
    p.oval(HAIR, 20, 26, 11, 6)                                                     # moustache
    p.oval(HAIR, 29, 26, 11, 6)
    if mood == "happy":
        p.oval((130, 40, 40), 24, 30.5, 12, 5)
        p.rect(WHITE, 26, 31, 8, 1.6)
    elif mood == "wow":
        p.oval((130, 40, 40), 27, 31, 6, 5)
    elif mood == "sad":
        p.line(INK, 26, 34.5, 30, 33, 1)
        p.line(INK, 30, 33, 34, 34.5, 1)
    else:
        p.line(INK, 27, 33.5, 33, 33.5, 1)
    return p.surface.convert_alpha()


@functools.lru_cache(maxsize=None)
def dealer_back(step=0, s=1.0):
    """From behind, for carrying: 64 x 66."""
    p = Pen(64, 66, s)
    for x, up in ((20, step == 1), (34, step == 2)):
        p.box((66, 72, 104), x, 46, 11, 14 - up * 4)
        p.box((70, 42, 30), x - 1, 58 - up * 4, 13, 6, 2)
    for x in (2, 51):
        p.ball(SHIRT_D, x, 14, 12, 26)
        p.ball(SKIN, x + 1, 8, 10, 10)
    p.ball(SHIRT, 9, 18, 46, 36)
    p.poly(STRAP, (20, 20), (24, 20), (34, 50), (30, 50))
    p.poly(STRAP, (44, 20), (40, 20), (30, 50), (34, 50))
    p.box((66, 72, 104), 14, 46, 36, 5, 2)
    for x in (13, 41):
        p.ball(HAIR, x, 8, 10, 13)
    p.ball(SKIN, 17, 0, 30, 26)
    p.oval(INK, 16, 10, 32, 17)
    p.oval(HAIR, 17, 11, 30, 15)
    p.oval(SKIN, 19, 2, 26, 14)
    p.oval((255, 226, 200), 25, 3, 10, 5)
    return p.surface.convert_alpha()


# ---- customers ----

LOOKS = (   # skin, hair, clothes, and what's on the head
    ((240, 196, 160), (120, 70, 40), (196, 90, 80), "bun"),
    ((160, 104, 70), (40, 30, 30), (240, 190, 70), "short"),
    ((250, 212, 186), (210, 210, 214), (150, 110, 180), "bun"),
    ((206, 150, 108), (50, 34, 28), (80, 140, 200), "cap"),
    ((118, 76, 54), (30, 24, 26), (110, 170, 110), "long"),
    ((248, 206, 176), (220, 150, 60), (90, 100, 150), "long"),
    ((236, 190, 150), (90, 60, 40), (220, 220, 210), "hat"),
    ((190, 134, 94), (60, 40, 34), (210, 110, 150), "short"),
)


@functools.lru_cache(maxsize=None)
def customer(look, step=0, s=1.0, mood="calm"):
    """Facing right a little, 32 x 44."""
    skin, hair, clothes, top = LOOKS[look]
    dark = tuple(c * 3 // 4 for c in clothes)
    p = Pen(32, 44, s)
    for x, up in ((10, step == 1), (17, step == 2)):
        p.box((70, 70, 90), x, 35, 5, 7 - up * 2)
    p.box(clothes, 7, 22, 18, 15, 5)
    p.box(dark, 20, 25, 8, 5, 2)
    p.ball(skin, 26, 25, 4, 5)
    if top == "long":
        p.ball(hair, 4, 4, 18, 24)
    if top == "bun":
        p.ball(hair, 3, 2, 9, 9)
    p.ball(hair, 6, 2, 20, 19)
    p.ball(skin, 9, 5, 18, 17)
    p.poly(hair, (8, 11), (10, 3), (20, 2), (27, 7), (16, 8))
    if top == "cap":
        p.poly((200, 60, 60), (7, 8), (10, 1), (22, 1), (25, 7), (31, 8), (31, 10), (8, 10))
    if top == "hat":
        p.box((120, 84, 50), 10, 0, 15, 7, 2)
        p.box((120, 84, 50), 4, 6, 27, 3, 1)
    p.oval(INK, 17, 11, 2.4, 3.4)
    p.oval(INK, 23, 11, 2.4, 3.4)
    if mood == "angry":
        p.line(INK, 15, 8, 19, 10, 1.4)
        p.line(INK, 26, 8, 22.5, 10, 1.4)
        p.line(INK, 18, 18.5, 24, 17, 1.2)
    elif mood == "happy":
        p.oval((150, 50, 50), 18, 15.5, 7, 4)
    else:
        p.line(INK, 18, 17.5, 23, 17.5, 1.2)
    return p.surface.convert_alpha()


# ---- the road ----

@functools.lru_cache(maxsize=None)
def truck(lean=0):
    """From behind, 92 x 74."""
    p = Pen(48, 40, 2)
    o = lean
    for x in (5, 34):
        p.box((30, 30, 36), x, 30, 9, 9, 2)
    p.box((60, 62, 70), 4, 29, 40, 4)
    p.poly((226, 206, 160), (5 + o, 2), (43 + o, 2), (43, 30), (5, 30))
    p.poly((198, 174, 126), (8 + o, 5), (40 + o, 5), (40, 28), (8, 28))
    p.line(INK, 24 + o, 5, 24, 28, 1)
    p.rect(STRAP, 10 + o * .6, 11, 28, 7, 1)
    for i, x in enumerate((13, 18, 23, 28, 33)):
        p.rect(CREAM, x + o * .6, 13, 3, 3)
    p.box((220, 60, 50), 5, 30, 5, 3)
    p.box((220, 60, 50), 38, 30, 5, 3)
    p.box(SILVER, 1 + o, 9, 3, 7)
    p.box(SILVER, 44 + o, 9, 3, 7)
    return p.surface.convert_alpha()


def _car(p, color):
    dark = tuple(c * 2 // 3 for c in color)
    for x in (6, 34):
        p.box((30, 30, 36), x, 36, 8, 8, 2)
    p.poly(dark, (13, 12), (35, 12), (41, 24), (7, 24))
    p.poly((170, 210, 224), (15, 14), (33, 14), (37, 23), (11, 23))
    p.box(color, 4, 24, 40, 14, 4)
    p.box((230, 60, 50), 6, 27, 7, 4)
    p.box((230, 60, 50), 35, 27, 7, 4)
    p.box(WHITE, 19, 31, 10, 4)


def car_red(p):
    _car(p, (206, 72, 62))


def car_blue(p):
    _car(p, (74, 120, 196))


def goose(p):
    p.line((240, 150, 40), 20, 36, 20, 45, 2)
    p.line((240, 150, 40), 28, 36, 28, 45, 2)
    p.ball((170, 160, 146), 8, 20, 32, 19)
    p.ball(WHITE, 8, 28, 12, 10)
    p.line(INK, 34, 26, 37, 8, 7)
    p.ball(INK, 31, 3, 11, 9)
    p.poly((240, 150, 40), (42, 6), (48, 8), (42, 10))
    p.oval(WHITE, 32, 8, 7, 3)


def pothole(p):
    p.oval((44, 44, 50), 2, 30, 44, 14)
    p.oval((24, 24, 28), 6, 33, 36, 9)


def cone(p):
    p.box((230, 110, 40), 10, 40, 28, 4)
    p.poly((240, 124, 44), (21, 10), (27, 10), (34, 40), (14, 40))
    p.poly(WHITE, (19, 20), (29, 20), (31, 28), (17, 28))


def tree(p):
    p.box(WOOD_D, 21, 30, 6, 17)
    p.ball((60, 122, 62), 6, 4, 36, 30)
    p.oval((92, 156, 80), 12, 8, 14, 11)


def mailbox(p):
    p.box(WOOD_D, 22, 26, 4, 21)
    p.box((90, 120, 180), 12, 14, 24, 13, 5)
    p.box((210, 50, 50), 35, 10, 3, 8)


# ---- things on the floor, for the big lift ----

def cat(p):
    p.line(INK, 38, 32, 45, 18, 5)
    p.line((226, 142, 66), 38, 32, 45, 18, 3)
    p.ball((226, 142, 66), 10, 22, 30, 18)
    p.poly((226, 142, 66), (5, 20), (6, 9), (12, 14), (18, 9), (20, 20))
    p.ball((226, 142, 66), 4, 13, 17, 14)
    p.oval(INK, 8, 18, 2.4, 3)
    p.oval(INK, 14, 18, 2.4, 3)
    for x in (14, 31):
        p.box(WHITE, x, 38, 5, 4, 1)
    for x in (22, 28, 34):
        p.line((180, 100, 40), x, 23, x, 29, 2)


def box(p):
    p.box((196, 150, 96), 5, 14, 38, 28)
    p.rect((226, 196, 140), 21, 14, 6, 28)
    p.rect((150, 108, 64), 5, 14, 38, 3)
    p.line((190, 50, 50), 31, 30, 38, 30, 1.5)


def plant(p):
    p.poly((190, 96, 62), (12, 28), (36, 28), (32, 44), (16, 44))
    for x, y in ((6, 12), (16, 4), (27, 6), (32, 15), (18, 16)):
        p.ball((80, 146, 74), x, y, 12, 14)


def hydrant(p):
    p.box((212, 62, 52), 14, 14, 20, 28, 3)
    p.ball((212, 62, 52), 14, 6, 20, 16)
    p.box((236, 190, 70), 8, 23, 6, 7, 1)
    p.box((236, 190, 70), 34, 23, 6, 7, 1)
    p.box((160, 40, 36), 10, 41, 28, 4)
