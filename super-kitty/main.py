"""Super Kitty: follow the rat, help your friends, win back the rainbow."""
import math

import art
import core
import makekitty
import story
import worldmap
from core import SUN, W, center, controls, feet, frame, now, panel, say, screen, sfx, state, text


def title():
    """Returns "play", "dress" or "new"."""
    core.music("home")
    say("title")
    options = ["play", "dress", "new"] if state["look"] else ["play"]
    at = 0
    look = state["look"] or makekitty.DEFAULT
    arch = art.rainbow(core.RAINBOW, 440, 180, 9)
    while True:
        move = controls.pressed("right") - controls.pressed("left")
        if move and len(options) > 1:
            at = (at + move) % len(options)
            sfx("move")
            say("menu_" + options[at])
        screen.blit(art.meadow(2, horizon=170), (0, 0))
        center(arch, W / 2, 108)
        center(text("Super Kitty", 72, SUN), W / 2, 62 + 3 * math.sin(now() * .05))
        feet(art.cat(look, "cheer" if now() % 240 < 60 else "stand", now() // 12, 112), W / 2, 208)
        feet(art.friend("rat", "stand", now() // 9, 58, True), 400 + 26 * math.sin(now() * .02), 200)
        if state["name"]:
            center(text(state["name"], 26), W / 2 - 120, 180)
        for i, o in enumerate(options):
            x = W / 2 + (i - (len(options) - 1) / 2) * 74
            panel((x - 28, 212, 56, 48), (255, 250, 220) if i == at else (214, 206, 226), SUN if i == at else core.INK)
            if o == "play":
                core.arrow(x - 2, 236, 1, 0, (90, 200, 100), 17)
            elif o == "dress":
                center(art.cat(look, "stand", 0, 42), x, 236)
            else:
                center(art.rainbow(core.RAINBOW, 44, 26, 3), x, 238)
        x = W / 2 + (at - (len(options) - 1) / 2) * 74
        core.button("A", x + 26, 256)
        frame(False)
        if controls.pressed("a"):
            sfx("ok")
            if options[at] != "new" or sure():
                return options[at]
            say("menu_new")


def sure():
    say("sure")
    yes = False
    while True:
        if controls.pressed("left") or controls.pressed("right"):
            yes = not yes
            sfx("move")
        screen.blit(art.meadow(2, horizon=170), (0, 0))
        center(art.rainbow(core.RAINBOW, 160, 90, 9), W / 2, 90)
        for x, kind, on in ((170, "cross", not yes), (310, "check", yes)):
            if on:
                panel((x - 42, 148, 84, 84), (255, 250, 220), SUN, 16, 4)
            center(art.thing(kind, 66 if on else 44), x, 190)
        core.button("A", 310 if yes else 170, 244)
        frame(False)
        if controls.pressed("b"):
            return False
        if controls.pressed("a"):
            sfx("ok")
            return yes


def main():
    while True:
        what = title()
        core.wipe()
        if what == "dress" or not state["look"]:
            made = makekitty.make(state["look"], state["name"])
            core.wipe()
            if not made:
                continue
            state["look"], state["name"] = made
            core.store()
        if what == "new":
            state.update(helped=[], plays={}, story=False, done=False)
            core.store()
        try:
            if not state["story"]:
                story.beginning()
                state["story"] = True
                core.store()
            worldmap.play()
        except core.GoBack:
            core.wipe()


if __name__ == "__main__":
    try:
        main()
    except core.Quit:
        core.store()
