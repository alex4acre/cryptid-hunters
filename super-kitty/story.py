"""The beginning and the end."""
import math

import art
import core
from core import W, center, controls, feet, frame, now, screen, sfx, state


def town(arch):
    screen.blit(art.meadow(3, horizon=130), (0, 0))
    if arch:
        center(arch, W / 2, 78)
    for i, k in enumerate(("home", "bakery", "pancakes", "roofs")):
        feet(art.place(k), 60 + i * 120, 172)


def beginning():
    look = state["look"]
    core.music("home")
    full = art.rainbow(core.RAINBOW, 400, 130, 9)
    friends = ["duck", "puppy", "bunny", "bear"]

    def one():
        town(full)
        for i, f in enumerate(friends):
            feet(art.friend(f, "cheer", (now() // 10 + i) % 4, 58), 60 + i * 62, 240 - abs(math.sin(now() * .08 + i)) * 8)
        feet(art.cat(look, "cheer", now() // 10, 80), 350, 246)
    core.tell("story1", one)
    core.music("play")
    sfx("squeak")
    begun = now()

    def two():      # the rat pulls the rainbow into his sack, band by band
        t = now() - begun
        left = max(0, 7 - t // 22)
        town(art.rainbow([c if i >= 7 - left else None for i, c in enumerate(core.RAINBOW)], 400, 130, 9) if left else None)
        feet(art.friend("rat", "cheer", now() // 6, 96), 240, 250)
        feet(art.thing("sack", 40 + min(30, t // 5)), 296, 248)
        for i, f in enumerate(friends):
            feet(art.friend(f, "sad", 0, 48), 40 + i * 40, 226)
    core.tell("story2", two)
    begun = now()
    sfx("squeak")

    def three():
        t = now() - begun
        town(None)
        feet(art.cat(look, "jump" if t % 60 < 20 else "stand", now() // 6, 88), 130 + min(60, t * .5), 246)
        x = 260 + t * 2.4
        feet(art.friend("rat", "stand", now() // 4, 76), x, 246 - abs(math.sin(t * .2)) * 10)
        feet(art.thing("sack", 58), x - 40, 236 - abs(math.sin(t * .2)) * 10)
    core.tell("story3", three)
    core.wipe()


def ending():
    look = state["look"]
    core.music("home")

    def room(rat, pose):
        screen.blit(art.meadow(8, (255, 226, 160), (240, 190, 96), 160), (0, 0))
        feet(art.place("rat"), 90, 170)
        feet(art.friend("rat", rat, now() // 12, 104), 290, 246)
        feet(art.cat(look, pose, now() // 12, 104), 150, 246)
    core.tell("end1", lambda: room("sad", "stand"))
    core.tell("end2", lambda: room("sad", "stand"))
    core.say("end3")
    while True:
        room("sad", "stand")
        core.subtitle(core.LINES["end3"])
        core.button("A", 220, 130)
        center(art.thing("heart", int(34 + 4 * math.sin(now() * .12))), 256, 130)
        frame(False)
        if controls.pressed("a"):
            break
    sfx("match")
    bits = core.Bits()
    for t in range(80):
        screen.blit(art.meadow(8, (255, 226, 160), (240, 190, 96), 160), (0, 0))
        k = min(1, t / 25)
        feet(art.friend("rat", "cheer", 0, 120, True), 290 - 18 * k, 250)
        feet(art.cat(look, "hug", 0, 120), 150 + 52 * k, 250)
        if t > 25 and t % 12 == 0:
            bits.burst(238, 130, [(250, 90, 120), (255, 170, 200)], 8, 3)
        bits.draw()
        frame(False)
    begun = now()

    def back():
        got = min(7, (now() - begun) // 20)
        town(art.rainbow(art.pieces(range(got)), 400, 130, 9))
        feet(art.friend("rat", "cheer", now() // 10, 90), 290, 250)
        feet(art.cat(look, "cheer", now() // 10, 90), 190, 250)
    sfx("rainbow")
    core.tell("end4", back)
    party()


def party():
    """Everybody dances. The stick makes her kitty dance, A throws confetti."""
    look = state["look"]
    core.music("party")
    core.say("end5")
    bits = core.Bits()
    full = art.rainbow(core.RAINBOW, 400, 130, 9)
    crowd = ["duck", "kitten", "puppy", "bear", "bird0", "bird1", "bird2", "bird3", "owl", "bunny"]
    x, hop, age, ended, moved = 240.0, 0, 0, False, 0
    while True:
        age += 1
        town(full)
        if age % 7 == 0:
            bits.rain()
        beat = now() / 18 * math.pi
        for i, f in enumerate(crowd):
            feet(art.friend(f, "cheer" if (now() // 36 + i) % 2 else "stand", now() // 9 + i, 46), 30 + i * 47,
                 196 - abs(math.sin(beat + i)) * 7)
        feet(art.friend("rat", "cheer", now() // 9, 66, now() % 72 < 36), 360, 250 - abs(math.sin(beat)) * 9)
        x = max(50, min(W - 50, x + controls.x * 2.5))
        moved = 30 if controls.x or controls.y else moved - 1
        if hop <= 0 and (controls.pressed("up") or controls.pressed("a")):
            hop = 30
            sfx("jump")
        if controls.pressed("a"):
            bits.burst(x, 170, n=40, speed=6)
            sfx("pop")
        hop -= 1
        low = 8 if controls.y > 0 else 0
        up = math.sin(max(0, hop) / 30 * math.pi) * 46
        turned = moved > 0 and now() // 12 % 2 == 1
        feet(art.cat(look, "cheer" if moved > 0 or hop > 0 else "stand", now() // 8, 96, turned), x, 262 + low - up)
        bits.draw()
        center(core.text(state["name"] + "!", 44), W / 2, 24)
        if age > 420 and not ended:
            core.say("end6")
            ended = True
        if ended:
            core.button("B", 26, 24)
            center(art.thing("print", 26), 54, 24)
        if ended and controls.pressed("b"):
            break
        frame(False)
    core.wipe()
