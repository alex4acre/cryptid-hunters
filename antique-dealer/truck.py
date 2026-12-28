"""Deliveries: first the big lift out of the shop, then the drive."""
import math
import random

import pygame

import art
import settings
from engine import GOLD, H, INK, RED, W, WHITE

MIDDLE = W // 2


class Bumps:
    """How much of the piece is still fine, and the shaking when it isn't."""

    def __init__(self, g, condition=100):
        self.g, self.condition, self.safe, self.note = g, condition, 0.0, ""

    def hit(self, cost, note, sound="bump"):
        if self.safe > 0:
            return False
        self.condition = max(0, self.condition - cost)
        self.safe, self.note = 1.4, note
        self.g.play(sound)
        return True

    def tick(self, dt):
        self.safe = max(0.0, self.safe - dt)
        return random.randint(-2, 2) if self.safe > 1.1 else 0

    def draw(self, title, done):
        g = self.g
        pygame.draw.rect(g.screen, INK, (0, 0, W, 18))
        g.write(title, 10, 3, 17, WHITE)
        g.write(f"Piece: {self.condition}%", W - 10, 3, 17, GOLD if self.condition > 50 else (255, 120, 110), "right")
        pygame.draw.rect(g.screen, (90, 74, 70), (142, 6, 100, 6), border_radius=3)
        pygame.draw.rect(g.screen, GOLD, (142, 6, max(4, int(100 * min(1, done))), 6), border_radius=3)
        if self.safe > 0:
            g.write(self.note, MIDDLE, 26, 26, WHITE, "center", INK)


def get_ready(g, title, lines, picture):
    """Wait for A."""
    time = 0.0
    while True:
        time += g.frame()
        if time > .3 and g.controls.pressed("a"):
            return
        g.screen.fill((58, 74, 92))
        g.panel(24, 18, 336, 180)
        g.write(title, 40, 28, 26, RED)
        g.screen.blit(picture, (346 - picture.get_width(), 56))
        for i, line in enumerate(lines):
            g.write(line, 40, 62 + i * 22, 20)
        g.write("A: go!", MIDDLE, 176, 20, art.SHIRT_D, "center")


# ---- the big lift ----

class Carry:
    """The piece leans, and leaning steers. Too far, and it falls."""

    def __init__(self):
        self.x, self.tilt, self.speed = float(MIDDLE), 0.0, 0.0

    def step(self, dt, lean, steady=False, wobble=0.0):
        """Returns True when it falls."""
        push = self.tilt * settings.TIPPY + lean * settings.LEAN_POWER + wobble
        self.speed += (push - self.speed * (4.5 if steady else 1.8)) * dt
        if steady:
            self.speed -= self.tilt * 3 * dt
        self.tilt += self.speed * dt
        self.x += self.tilt * 105 * dt * (0.2 if steady else 1)
        if abs(self.tilt) >= 1:
            self.tilt, self.speed = 0.0, 0.0
            return True
        return False


LIFT = 1080                     # how far it is to the truck
DOOR, STREET, RAMP = 430, 560, 960


def lift_course(rng):
    """What's in the way: (how far, x, half its width, picture)."""
    course = []
    for far, names in ((110, ("box", "plant")), (215, ("cat", "box")), (320, ("plant", "cat")),
                       (630, ("hydrant",)), (735, ("cat", "box")), (840, ("cone", "plant"))):
        course.append((far, rng.choice((130, 165, 219, 254)), 15, rng.choice(names)))
    return course


def lift_picture(course):
    """The whole way, once, seen from above. It starts at the bottom."""
    s = pygame.Surface((W, LIFT + H)).convert()

    def band(far, length, color):
        pygame.draw.rect(s, color, (0, LIFT + H - far - length, W, length))

    def y(far):
        return LIFT + H - far

    band(-60, DOOR + 60 + 70, (156, 108, 70))
    for i in range(0, DOOR + 70, 14):
        pygame.draw.line(s, (138, 92, 58), (0, y(i)), (W, y(i)))
    band(DOOR + 70, 22, (92, 58, 40))
    band(STREET + 32 - 100, LIFT + H, (178, 178, 172))
    for i in range(STREET - 60, LIFT + H, 40):
        pygame.draw.line(s, (150, 150, 146), (0, y(i)), (W, y(i)), 2)
    # shop walls and the door
    for x in (0, 310):
        pygame.draw.rect(s, (112, 64, 54), (x, y(DOOR + 70), 74, DOOR + 200))
        for i in range(0, DOOR, 70):
            pygame.draw.rect(s, art.WOOD_D, (x + 10, y(i + 60), 54, 56))
            s.blit(art.item(("clock_cuckoo", "vase_blue", "radio", "lamp_stained", "phone", "doll")[i // 70 % 6], 1),
                   (x + 13, y(i + 56)))
    for x, w in ((0, 118), (266, 118)):
        pygame.draw.rect(s, (74, 44, 34), (x, y(DOOR + 92), w, 30))
        pygame.draw.rect(s, (120, 70, 48), (x, y(DOOR + 92), w, 6))
    # the truck
    pygame.draw.rect(s, (226, 206, 160), (108, y(LIFT + H), 168, H - 104 + LIFT - RAMP - 100))
    pygame.draw.rect(s, (62, 50, 46), (122, y(LIFT + H), 140, H - 112 + LIFT - RAMP - 100))
    pygame.draw.polygon(s, (150, 156, 166), ((132, y(RAMP + 200)), (252, y(RAMP + 200)), (262, y(RAMP + 70)), (122, y(RAMP + 70))))
    for i in range(80, 200, 14):
        pygame.draw.line(s, (120, 126, 136), (126, y(RAMP + i)), (258, y(RAMP + i)), 2)
    for far, x, _, name in course:
        s.blit(art.item(name, 1), (x - 24, y(far + 70) - 40))
    return s


def big_lift(g, item, bumps, rng=random):
    get_ready(g, "The big lift", ("Lean left and right to", "keep it from falling.", "It walks where it leans!",
                                  "B: stop and get steady"), art.item(item["picture"], 2))
    g.set_up_leaning()
    course = lift_course(rng)
    ground = lift_picture(course)
    big = art.item(item["picture"], 2.2)
    turned = [pygame.transform.rotate(big, -a * 3).convert_alpha() for a in range(-13, 14)]
    carry, far, time, gust = Carry(), 0.0, 0.0, 0.0
    missed = set()
    while far < LIFT:
        dt = g.frame()
        time += dt
        steady = g.controls.held("b")
        gust = math.sin(time * 1.3) * .22 + math.sin(time * 2.9) * .16
        gust += g.lean.apart * .5 * math.sin(time * 7)          # both hands together, please
        if carry.step(dt, g.lean.value, steady, gust):
            bumps.safe = 0
            bumps.hit(25, "Oops! Dropped it!", "crash")
        if not steady:
            far += settings.LIFT_SPEED * dt
        low, high = (150, 234) if DOOR - 5 < far < DOOR + 30 or far > RAMP else (102, 282)
        if not low <= carry.x <= high:
            wall = "Mind the door!" if far < STREET else "Stay on the ramp!" if far > RAMP else "Stay on the path!"
            bumps.hit(12, wall)
            carry.speed = -.5 if carry.x > high else .5
            carry.tilt *= .3
            carry.x = max(low, min(high, carry.x))
        for i, (at, x, half, name) in enumerate(course):
            if i not in missed and abs(at - far) < 9 and abs(x - carry.x) < half + 17:
                missed.add(i)
                if bumps.hit(12, "Meow!" if name == "cat" else "Bump!"):
                    carry.speed += .9 if carry.x > x else -.9
        shake = bumps.tick(dt)
        g.screen.blit(ground, (shake, H - ground.get_height() + int(far)))
        x = int(carry.x) + shake
        image = turned[max(0, min(26, 13 + round(carry.tilt * 13)))]
        pygame.draw.ellipse(g.screen, (90, 74, 62), (x - 32, 186, 64, 16))
        g.screen.blit(image, image.get_rect(midbottom=(x + int(carry.tilt * 14), 156)))
        step = 0 if steady else 1 + int(time * 5) % 2
        g.screen.blit(art.dealer_back(step), (x - 32, 134))
        # how close it is to falling
        pygame.draw.rect(g.screen, INK, (MIDDLE - 62, 203, 124, 10), border_radius=5)
        for part, color in ((60, (220, 70, 60)), (42, GOLD), (22, (90, 190, 100))):
            pygame.draw.rect(g.screen, color, (MIDDLE - part, 205, part * 2, 6), border_radius=3)
        pygame.draw.rect(g.screen, WHITE, (MIDDLE - 2 + int(carry.tilt * 58), 201, 5, 14))
        bumps.draw("To the truck!", far / LIFT)
    g.play("yes")


# ---- the drive ----

HORIZON = 82
NEAR, DEPTH, WIDE = 12.0, 1500, 2400      # how the road shrinks into the distance


def bend(far):
    """How the road curves here, from -1 to 1. Straight at both ends."""
    ends = max(0.0, min(1.0, far / 200, (settings.DRIVE_LENGTH - far) / 200))
    return ends * (math.sin(far / 135) * .7 + math.sin(far / 57) * .3)


def drive_course(rng):
    """Things on the road: [how far, place on the road, name, its own speed]."""
    course, far = [], 190
    while far < settings.DRIVE_LENGTH - 120:
        name = rng.choice(("car_red", "car_blue", "pothole", "goose", "cone"))
        course.append([float(far), rng.choice((-.55, 0.0, .55)), name, 24 if name.startswith("car") else 0])
        far += rng.randint(105, 160)
    return course


class Driving:
    def __init__(self):
        self.x, self.turn, self.speed, self.far = 0.0, 0.0, 0.0, 0.0
        self.sway, self.sway_speed = 0.0, 0.0

    def step(self, dt, lean, brake):
        """A big truck: slow to turn, and what's in the back swings the other way."""
        want = settings.TRUCK_SPEED * (0.35 if brake else 1) * (0.6 if abs(self.x) > 1 else 1)
        self.speed += (want - self.speed) * min(1, dt * 1.6)
        before = self.turn
        self.turn += (lean * 1.15 - self.turn) * min(1, dt * 2.6)
        rate = self.speed / settings.TRUCK_SPEED
        self.x += (self.turn - bend(self.far) * .5) * rate * dt
        self.x = max(-1.35, min(1.35, self.x))
        self.far += self.speed * dt
        self.sway_speed += (-(self.turn - before) / max(dt, .001) * 4.5 - self.sway * 14 - self.sway_speed * 2.6) * dt
        if abs(self.x) > 1:
            self.sway_speed += math.sin(self.far * 1.7) * 9 * dt
        self.sway += self.sway_speed * dt


def drive(g, bumps, rng=random):
    g.set_up_leaning()
    has_lean = bool(g.lean.poses)
    get_ready(g, "The delivery", ("Lean to steer. It's a big truck!" if has_lean else "Stick: steer. It's a big truck!",
                                  "B: brake", "A: honk, for the geese", "Sharp turns shake the load!"), art.truck(0))
    course, truck = drive_course(rng), Driving()
    sky = pygame.Surface((W, HORIZON)).convert()
    for y in range(HORIZON):
        k = y / HORIZON
        pygame.draw.line(sky, (int(120 + 110 * k), int(176 + 40 * k), int(226 - 20 * k)), (0, y), (W, y))
    for x, w, h in ((-20, 150, 34), (90, 170, 24), (220, 200, 40)):
        pygame.draw.ellipse(sky, (112, 156, 122), (x, HORIZON - h, w, h * 2))
    rows = [(y, DEPTH / (y - HORIZON + 2)) for y in range(HORIZON, H, 3)]
    sizes = [n / 10 for n in range(1, 23)]
    trees = [(at, side * rng.uniform(1.5, 2.4), rng.choice(("tree", "tree", "mailbox")))
             for at in range(20, settings.DRIVE_LENGTH + 100, 26) for side in (-1, 1)]
    honk, done = 0.0, set()

    def place(ahead, across):
        """Where something is on the screen, and how big."""
        z = ahead + NEAR
        y = HORIZON - 2 + DEPTH / z
        half = WIDE / z
        middle = MIDDLE + bend(truck.far + min(ahead, 90)) * min(ahead, 90) ** 2 * .015 - truck.x * half
        return middle + across * half, y, half

    def thing(name, ahead, across):
        x, y, half = place(ahead, across)
        size = max(sizes[0], min(sizes[-1], round(half / 95, 1)))
        image = art.item(name, size)
        g.screen.blit(image, (int(x) - image.get_width() // 2, int(y) - image.get_height()))

    while truck.far < settings.DRIVE_LENGTH:
        dt = g.frame()
        truck.step(dt, g.lean.value, g.controls.held("b"))
        honk = max(0.0, honk - dt)
        if g.controls.pressed("a") and not honk:
            honk = .8
            g.play("horn")
        if abs(truck.sway) > 1:
            if bumps.hit(10, "The load shifted!"):
                truck.sway_speed *= -.3
        for i, one in enumerate(course):
            one[0] += one[3] * dt if one[0] - truck.far < 90 else 0
            ahead = one[0] - truck.far
            if one[2] == "goose" and honk and 0 < ahead < 60:
                one[1] += (1.8 if one[1] >= 0 else -1.8) * dt * 1.6
            wide = {"pothole": .36, "goose": .34, "cone": .32}.get(one[2], .45)
            if i not in done and 0 <= ahead < 5.5 and abs(one[1] - truck.x) < wide:
                done.add(i)
                note = {"pothole": "Pothole!", "goose": "HONK! Angry goose!", "cone": "There goes a cone!"}.get(one[2], "Crunch!")
                if bumps.hit(10 if not one[3] else 18, note, "crash" if one[3] else "bump"):
                    truck.speed *= .4
                    truck.sway_speed += rng.choice((-2, 2))
        shake = bumps.tick(dt)
        # the road, from the horizon to the front
        g.screen.blit(sky, (0, 0))
        for y, z in rows:
            ahead = z - NEAR
            stripe = int(truck.far + ahead) // 8 % 2
            half = WIDE / z
            x = MIDDLE + bend(truck.far + min(ahead, 90)) * min(max(ahead, 0), 90) ** 2 * .015 - truck.x * half
            g.screen.fill((104, 160, 84) if stripe else (94, 148, 76), (0, y, W, 3))
            g.screen.fill(WHITE if stripe else (206, 70, 60), (int(x - half * 1.07), y, int(half * 2.14), 3))
            g.screen.fill((88, 88, 96) if stripe else (82, 82, 90), (int(x - half), y, int(half * 2), 3))
            if stripe:
                for lane in (-.33, .33):
                    g.screen.fill((226, 216, 170), (int(x + lane * half), y, max(1, int(half * .03)), 3))
        near = [(at - truck.far, across, name) for at, across, name in trees if 1 < at - truck.far < 95]
        near += [(one[0] - truck.far, one[1], one[2]) for i, one in enumerate(course)
                 if -1 < one[0] - truck.far < 95 and i not in done]
        for ahead, across, name in sorted(near, reverse=True):
            thing(name, ahead, across)
        image = art.truck(max(-4, min(4, round(truck.sway * 4))))
        g.screen.blit(image, (MIDDLE - 48 + int(truck.turn * 6) + shake, 134 + (int(truck.far) % 2 if truck.speed > 20 else 0)))
        if honk:
            g.write("HONK!", MIDDLE + 56, 128, 20, GOLD, "left", INK)
        bumps.draw("Delivery", truck.far / settings.DRIVE_LENGTH)
    g.play("yes")


def deliver(g, item, rng=random):
    """Both parts. Returns the condition it arrives in."""
    bumps = Bumps(g)
    big_lift(g, item, bumps, rng)
    bumps.safe = 0
    drive(g, bumps, rng)
    return bumps.condition
