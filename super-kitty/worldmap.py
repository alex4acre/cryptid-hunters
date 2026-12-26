"""The path through Kitty Town."""
import math
import random

import pygame

import art
import core
import story
from core import INK, RAINBOW, WHITE, H, W, center, controls, feet, frame, now, say, screen, sfx, state
from games import GAMES

# Places on the path: name, x, y, who needs help. The path forks twice, so she chooses.
SPOTS = [("home", 90, 200, None), ("park", 300, 196, "duck"), ("roofs", 500, 158, "kitten"), ("bath", 620, 240, "puppy"),
         ("pancakes", 810, 198, "bear"), ("song", 1010, 158, "bird1"), ("memory", 1130, 240, "owl"),
         ("bakery", 1320, 198, "bunny"), ("rat", 1540, 200, None)]
PATHS = [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4), (4, 5), (4, 6), (5, 7), (6, 7), (7, 8)]
COLOR = {"park": 0, "roofs": 1, "bath": 2, "pancakes": 3, "song": 4, "memory": 5, "bakery": 6}
WIDTH = 1650
SKY = 84        # the sky stays, the land below it scrolls
SPEED = 2.4


def bend(a, b):
    """The path between two places, as points two pixels apart."""
    (x0, y0), (x1, y1) = SPOTS[a][1:3], SPOTS[b][1:3]
    n = int(math.hypot(x1 - x0, y1 - y0) / 2)
    out = []
    for i in range(n + 1):
        t = i / n
        ease = t * t * (3 - 2 * t)
        wave = 8 * math.sin(t * math.tau) if y0 == y1 or abs(y0 - y1) < 5 else 0
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * ease + wave))
    return out


ROADS = {}
for _a, _b in PATHS:
    ROADS[_a, _b] = bend(_a, _b)
    ROADS[_b, _a] = ROADS[_a, _b][::-1]


def next_to(i):
    return [b for a, b in ROADS if a == i]


def route(a, b):
    """The places to walk through from a to b."""
    ways = [[a]]
    for w in ways:
        if w[-1] == b:
            return w
        ways += [w + [n] for n in next_to(w[-1]) if n not in w]
    return [a]


def missing():
    return [i for i, s in enumerate(SPOTS) if s[0] in COLOR and COLOR[s[0]] not in state["helped"]]


def rat_goal():
    left = missing()
    return left[0] if left else len(SPOTS) - 1


def house(name, y):
    """Those on the lower path are smaller, to leave the upper path free."""
    return art.place(name, .72 if y > 220 else 1)


_land = []


def land():
    if not _land:
        r = random.Random(7)
        s = pygame.Surface((WIDTH, H - SKY))
        s.blit(art.meadow(9, horizon=26, size=(WIDTH, H - SKY)), (0, 0))
        s.fill((150, 220, 130), (0, 0, WIDTH, 14))
        for grow, color in ((17, (196, 150, 96)), (14, (248, 218, 156))):
            for a, b in PATHS:
                for x, y in ROADS[a, b][::2]:
                    pygame.draw.ellipse(s, color, (x - grow, y - SKY - grow * .55, grow * 2, grow * 1.1))
        for a, b in PATHS:
            for x, y in ROADS[a, b][::9]:
                pygame.draw.ellipse(s, (228, 192, 126), (x + r.randint(-9, 9), y - SKY + r.randint(-4, 4), 5, 3))
        for i in (200, 725, 910, 1435):     # ponds and flowers in between
            pygame.draw.ellipse(s, (110, 190, 240), (i - 34, 232 - SKY, 68, 24))
            pygame.draw.ellipse(s, (170, 222, 250), (i - 25, 235 - SKY, 36, 8))
        for i in range(26):
            x, y = r.randrange(WIDTH), r.choice((r.randrange(SKY + 22, SKY + 40), r.randrange(H - 18, H - 6)))
            s.blit(art.thing("flower", 14), (x, y - SKY - 8))
        for name, x, y, who in SPOTS:
            pygame.draw.ellipse(s, (196, 150, 96), (x - 27, y - SKY - 12, 54, 26))
            pygame.draw.ellipse(s, RAINBOW[COLOR[name]] if name in COLOR else WHITE, (x - 23, y - SKY - 10, 46, 20))
            pygame.draw.ellipse(s, (255, 244, 214), (x - 17, y - SKY - 7, 34, 14))
            b = house(name, y)
            s.blit(b, (x - 24 - b.get_width() // 2, y - SKY - 14 - b.get_height()))
        _land.append(s.convert())
    return _land[0]


def sky():
    s = art.meadow(9, horizon=SKY + 20).copy()
    arch = art.rainbow(art.pieces(state["helped"]), 380, 78, 6)
    s.blit(arch, (W // 2 - 190, SKY - 76))
    return s.subsurface((0, 0, W, SKY)).copy()


class Map:
    def __init__(self, at):
        self.at = at
        self.thanked = None     # just helped, while the color flies up
        self.look = None        # where the camera looks, when not at her
        self.sky = sky()
        self.road, self.d = None, 0         # (from, to) and how far, while between places
        self.x, self.y = SPOTS[self.at][1:3]
        self.left = False
        self.walk = 0
        self.rat = rat_goal()
        self.hide = 0.0
        self.pause = 0
        self.idle = 0
        self.bits = core.Bits()
        self.cam = self.wanted()

    def wanted(self):
        return max(0, min(WIDTH - W, (self.x if self.look is None else self.look) - W * .45))

    def spot(self):
        """The place she is at, or close to."""
        if self.road is None:
            return self.at
        for end in self.road:
            if math.hypot(SPOTS[end][1] - self.x, SPOTS[end][2] - self.y) < 34:
                return end
        return None

    def steer(self):
        dx, dy = controls.x, controls.y
        self.pause -= 1
        moving = False
        if (dx or dy) and self.pause <= 0:
            size = math.hypot(dx, dy)
            dx, dy = dx / size, dy / size
            if self.road is None:
                best, pick = .3, None
                for n in next_to(self.at):
                    pts = ROADS[self.at, n]
                    q = pts[min(45, len(pts) - 1)]
                    vx, vy = q[0] - self.x, q[1] - self.y
                    s = (vx * dx + vy * dy * 1.6) / math.hypot(vx, vy * 1.6)
                    s += .05 if n in missing() else 0
                    if s > best:
                        best, pick = s, n
                if pick is not None:
                    self.road, self.d = (self.at, pick), 0
            if self.road:
                pts = ROADS[self.road]
                i = int(self.d / 2)
                a, b = pts[max(0, i - 4)], pts[min(len(pts) - 1, i + 4)]
                along = ((b[0] - a[0]) * dx + (b[1] - a[1]) * dy) / max(1, math.dist(a, b))
                if abs(along) > .2:
                    self.d += SPEED * (1 if along > 0 else -1)
                    moving = True
                    if dx:
                        self.left = dx < 0
                end = None
                if self.d >= (len(pts) - 1) * 2:
                    end = self.road[1]
                elif self.d <= 0:
                    end = self.road[0]
                if end is not None:
                    self.at, self.road = end, None
                    self.x, self.y = SPOTS[end][1:3]
                    self.arrive()
                else:
                    self.x, self.y = pts[int(self.d / 2)]
        self.walk = self.walk + 1 if moving else 0
        self.idle = 0 if moving else self.idle + 1

    def arrive(self):
        name = SPOTS[self.at][0]
        if self.at in missing():
            self.pause = 28
            sfx("pop")
            say("need_" + name)
        elif name == "rat":
            self.pause = 28
            say("need_rat" if not missing() else "locked")

    def draw(self, busy=False, rat_at=None):
        self.cam += (self.wanted() - self.cam) * .12
        ox = int(self.cam)
        screen.blit(self.sky, (0, 0))
        screen.blit(land(), (-ox, SKY))
        for i, (name, x, y, who) in enumerate(SPOTS):       # the parts of houses above the land
            if y - 14 - 100 < SKY and -60 < x - ox < W + 100:
                b = house(name, y)
                top = y - 14 - b.get_height()
                screen.blit(b, (x - 24 - b.get_width() // 2 - ox, top), (0, 0, b.get_width(), max(0, SKY - top)))
        goal = rat_goal()
        if not busy and self.spot() != goal:
            self.tracks(goal, ox)
        things = []
        for i, (name, x, y, who) in enumerate(SPOTS):
            if who and -80 < x - ox < W + 80:
                need = i in missing() and i != self.thanked
                things.append((y - 4, art.friend(who, "sad" if need and who != "kitten" else "cheer" if not need else "stand",
                                                 now() // 16 if not need else 0, 46, True), x + 34 - ox))
                if need:
                    by = y - 62 + 3 * math.sin(now() * .1 + i)
                    pygame.draw.ellipse(screen, INK, (x + 26 - ox, by - 14, 28, 27))
                    pygame.draw.ellipse(screen, WHITE, (x + 28 - ox, by - 12, 24, 23))
                    center(core.text("!", 26, (240, 70, 90), None), x + 40 - ox, by)
        if rat_at:
            rx, ry, up = rat_at
        else:
            rx, ry, up = SPOTS[self.rat][1] + 76, SPOTS[self.rat][2] + 2, 0
            near = math.hypot(rx - self.x, ry - self.y) < 120
            if near and self.hide == 0:
                sfx("squeak", .3)
            self.hide = max(0, min(1, self.hide + (.08 if near else -.05)))
        if self.hide < 1 or rat_at:
            image = art.friend("rat", "stand" if rat_at else "cheer" if now() % 160 < 60 else "stand", now() // 5, 48)
            if not rat_at and self.hide:
                image = image.subsurface((0, 0, image.get_width(), max(1, int(image.get_height() * (1 - self.hide)))))
            things.append((ry, image, rx - ox, up))
            if self.hide == 0 or rat_at:
                things.append((ry + 1, art.thing("sack", 26), rx - 22 - ox, up))
        pose = "blink" if now() % 200 < 7 else "stand"
        things.append((self.y + 6, art.cat(state["look"], pose, self.walk // 6, 62, self.left), self.x - ox))
        for t in sorted(things, key=lambda t: t[0]):
            feet(t[1], t[2], t[0] - (t[3] if len(t) > 3 else 0))
        self.bits.draw(ox)
        if busy:
            return
        here = self.spot()
        if here is not None and (SPOTS[here][0] in COLOR or here == 8 and not missing()):
            core.button("A", self.x - ox, self.y - 74)
        elif here == 8:
            center(art.thing("lock", 30), self.x - ox, self.y - 74)
        elif self.idle > 150:
            step = route(self.at if self.road is None else self.road[0], goal)
            if self.road:
                n = self.road[1] if self.road[1] in route(self.road[0], goal) else self.road[0]
            else:
                n = step[1] if len(step) > 1 else self.at
            vx, vy = SPOTS[n][1] - self.x, SPOTS[n][2] - self.y
            m = math.hypot(vx, vy) or 1
            push = 44 + 5 * math.sin(now() * .15)
            core.arrow(self.x - ox + vx / m * push, self.y - 26 + vy / m * push, vx / m, vy / m, size=13)

    def tracks(self, goal, ox):
        """The rat's paw prints lead to where he is hiding."""
        ways = route(self.at if self.road is None else self.road[0], goal)
        for a, b in zip(ways, ways[1:]):
            for i, (x, y) in enumerate(ROADS[a, b][8::11]):
                if -10 < x - ox < W + 10 and (abs(x - self.x) > 22):
                    glow = (now() // 7 - i) % 14 < 2
                    center(art.thing("print", 13 if glow else 9), x - ox, y + (3 if i % 2 else -3))

    def rat_runs(self, a, b):
        """The camera follows the rat to his next hiding place, and comes back."""
        pts = [p for u, v in zip(route(a, b), route(a, b)[1:]) for p in ROADS[u, v]]
        if not pts:
            return
        sfx("squeak")
        fast = max(3, len(pts) // 90)
        for i in range(0, len(pts), fast):
            x, y = pts[i]
            self.look = x
            self.draw(True, (x + 76 * i / len(pts), y, abs(math.sin(i * .05)) * 8))
            frame(False)
            if i // fast > 20 and controls.pressed("a"):
                break
        self.rat, self.hide = b, 0
        sfx("squeak")
        for i in range(40):
            self.look = SPOTS[b][1]
            self.draw(True)
            frame(False)
        self.look = None

    def won(self, name):
        """A new color flies up into the rainbow."""
        color = COLOR[name]
        old_goal = rat_goal()
        if color in state["helped"]:
            return
        self.pause = 0
        self.thanked = self.at
        say("got_" + str(color))
        for i in range(70):
            self.draw(True)
            t = i / 70
            x, y = self.x - self.cam + (W / 2 - self.x + self.cam) * t, self.y - 50 + (16 - self.y + 50) * t - 60 * math.sin(t * math.pi)
            pygame.draw.circle(screen, WHITE, (int(x), int(max(12, y))), 13)
            pygame.draw.circle(screen, RAINBOW[color], (int(x), int(max(12, y))), 11)
            frame(False)
        state["helped"].append(color)
        core.store()
        self.thanked = None
        self.sky = sky()
        sfx("rainbow")
        self.bits.burst(self.cam + W / 2, 20, [RAINBOW[color], WHITE], 50, 5)
        while core.talking():
            self.draw(True)
            frame(False)
        if rat_goal() != old_goal:
            self.rat_runs(old_goal, rat_goal())
        say("map_go" if missing() else "map_all")


_place = [0]


def play():
    core.music("map")
    m = Map(_place[0] if state["helped"] else 0)
    say("map_go" if missing() else "map_all")
    while True:
        m.steer()
        m.draw()
        frame()
        if not controls.pressed("a"):
            continue
        here = m.spot()
        if here is None:
            continue
        name = SPOTS[here][0]
        m.at, m.road = here, None
        m.x, m.y = SPOTS[here][1:3]
        _place[0] = here
        if name in GAMES:
            sfx("ok")
            level = min(3, 1 + state["plays"].get(name, 0))
            core.wipe()
            core.music("play")
            try:
                GAMES[name](level)
                won = True
                state["plays"][name] = state["plays"].get(name, 0) + 1
                core.store()
            except core.GoBack:
                won = False
            core.wipe()
            core.music("map")
            if won:
                m.won(name)
        elif name == "rat":
            if missing():
                sfx("oops")
                say("locked")
            else:
                sfx("ok")
                core.wipe()
                story.ending()
                state["done"] = True
                core.store()
                core.music("map")
        else:
            sfx("meow")
