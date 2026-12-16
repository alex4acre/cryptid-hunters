#!/usr/bin/env python3
"""Build art.ts (player, track signs, cryptid portraits) from simple shapes.

Run:  python3 tools/build_art.py
These are placeholder sprites; once a sprite is drawn by hand in the MakeCode
image editor, stop regenerating art.ts (or move that sprite out of this script).
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [["." for _ in range(w)] for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(self.h):
            for x in range(self.w):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def outline(self, c="f"):
        """Dark outline around every filled pixel (keeps sprites readable)."""
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y][x] != ".":
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.p[ny][nx] not in (".", c):
                        add.append((x, y))
                        break
        for x, y in add:
            self.p[y][x] = c

    def literal(self):
        return "img`\n" + "\n".join("        " + " ".join(r) for r in self.p) + "\n    `"


def player():
    c = Canvas(16, 16)
    c.rect(4, 2, 11, 3, "e")      # hat crown
    c.rect(2, 4, 13, 4, "e")      # brim
    c.rect(5, 5, 10, 8, "d")      # face
    c.px(6, 6, "f"); c.px(9, 6, "f")
    c.rect(4, 9, 11, 12, "4")     # orange hunter jacket
    c.rect(3, 9, 3, 11, "4"); c.rect(12, 9, 12, 11, "4")
    c.rect(7, 9, 8, 12, "5")      # zipper/strap
    c.rect(5, 13, 6, 14, "8"); c.rect(9, 13, 10, 14, "8")
    c.rect(5, 15, 6, 15, "e"); c.rect(9, 15, 10, 15, "e")
    c.outline("f")
    return c


def person(hat, skin, coat, pants, small=False, brim=True):
    """A villager facing the camera. small=True makes a kid."""
    c = Canvas(16, 16)
    top = 4 if small else 1
    c.rect(5, top, 10, top + 1, hat)
    if brim:
        c.rect(4, top + 2, 11, top + 2, hat)
    c.rect(5, top + 3, 10, top + 5, skin)
    c.px(6, top + 4, "f"); c.px(9, top + 4, "f")
    body = top + 6
    c.rect(4, body, 11, 12, coat)
    c.rect(3, body, 3, 11, coat); c.rect(12, body, 12, 11, coat)
    c.rect(3, 12, 3, 12, skin); c.rect(12, 12, 12, 12, skin)
    c.rect(5, 13, 6, 14, pants); c.rect(9, 13, 10, 14, pants)
    c.rect(5, 15, 6, 15, "e"); c.rect(9, 15, 10, 15, "e")
    c.outline("f")
    return c


def camper():
    return person("2", "d", "7", "8", brim=False)


def fisherman():
    return person("5", "d", "5", "8")


def kid():
    return person("8", "d", "2", "8", small=True)


def ranger():
    return person("d", "d", "6", "e")


def guide():
    return person("4", "d", "e", "8")


def storyteller():
    return person("3", "e", "a", "c", brim=False)


def teen():
    return person("2", "d", "9", "8", small=True, brim=False)


def warden():
    return person("6", "e", "7", "e")


def tracks():
    c = Canvas(16, 16)
    for x, y in ((2, 9), (7, 3), (10, 10)):
        c.ellipse(x + 2, y + 3, 1.6, 2.6, "e")
        for t in range(4):
            c.px(x + t, y, "e")
    return c


def bigfoot():
    c = Canvas(32, 32)
    c.rect(10, 22, 14, 29, "e"); c.rect(18, 22, 22, 29, "e")
    c.rect(9, 30, 14, 31, "c"); c.rect(18, 30, 23, 31, "c")
    c.rect(4, 11, 8, 25, "e"); c.rect(24, 11, 28, 25, "e")
    c.rect(4, 25, 7, 27, "c"); c.rect(25, 25, 28, 27, "c")
    c.ellipse(16, 16, 9.5, 9, "e")
    c.ellipse(19, 18, 4, 6, "c")
    c.ellipse(16, 7, 6, 6, "e")
    c.rect(15, 0, 17, 1, "e")
    c.ellipse(16, 8.5, 4, 3, "d")
    c.rect(12, 6, 20, 6, "c")
    c.px(14, 7, "f"); c.px(18, 7, "f")
    c.rect(15, 10, 17, 10, "c")
    c.outline("f")
    return c


def dogman():
    c = Canvas(32, 32)
    c.rect(11, 22, 14, 29, "b"); c.rect(18, 22, 21, 29, "b")
    c.rect(10, 30, 14, 31, "c"); c.rect(18, 30, 22, 31, "c")
    c.rect(6, 12, 8, 26, "b"); c.rect(24, 12, 26, 26, "b")
    for x in (5, 7, 9):
        c.px(x, 27, "1")
    for x in (23, 25, 27):
        c.px(x, 27, "1")
    c.ellipse(16, 17, 7.5, 8, "b")
    c.ellipse(16, 15, 3.5, 4.5, "d")
    for i in range(4):                     # ears
        c.rect(11 + i // 2, 1 + i, 13, 1 + i, "c")
        c.rect(19, 1 + i, 21 - i // 2, 1 + i, "c")
    c.ellipse(16, 7, 5.5, 5, "b")
    c.ellipse(16, 10, 3, 2.2, "d")
    c.rect(15, 8, 17, 8, "f")              # nose
    c.px(13, 6, "2"); c.px(19, 6, "2")     # glowing eyes
    c.px(15, 11, "1"); c.px(17, 11, "1")   # teeth
    c.outline("f")
    return c


def thunderbird():
    c = Canvas(32, 32)
    for side in (-1, 1):
        for i in range(12):
            x = 16 + side * (4 + i)
            top = 5 + (i * 3) // 11 - (2 if i > 8 else 0)
            bottom = 13 + (i * 9) // 11 - (i % 3)
            for y in range(top, bottom + 1):
                c.px(x, y, "e")
            c.px(x, top + 1, "4")
            c.px(x, top + 2, "4")
            c.px(x, bottom, "c")
            c.px(x, bottom - 1, "c")
    c.ellipse(16, 15, 4.5, 7.5, "e")
    c.ellipse(16, 16, 2.5, 4.5, "4")
    c.rect(12, 22, 20, 25, "e")
    for x in range(12, 21, 2):
        c.px(x, 26, "c")
    c.rect(13, 23, 14, 24, "5"); c.rect(18, 23, 19, 24, "5")
    c.ellipse(16, 6, 3.5, 3.5, "1")
    c.rect(15, 8, 17, 9, "4"); c.px(16, 10, "4")
    c.px(14, 5, "f"); c.px(18, 5, "f")
    c.outline("f")
    return c


def skunk_ape():
    """Shaggy reddish swamp ape with moss in its fur and stink lines."""
    c = Canvas(32, 32)
    c.rect(10, 23, 14, 29, "4"); c.rect(18, 23, 22, 29, "4")
    c.rect(9, 30, 14, 31, "e"); c.rect(18, 30, 23, 31, "e")
    c.rect(5, 12, 9, 26, "4"); c.rect(23, 12, 27, 26, "4")
    c.rect(5, 26, 8, 28, "e"); c.rect(24, 26, 27, 28, "e")
    c.ellipse(16, 17, 9, 8.5, "4")
    c.ellipse(16, 19, 4, 5, "e")
    for x, y in ((8, 15), (11, 21), (22, 14), (24, 20), (13, 13), (20, 24)):
        c.px(x, y, "7"); c.px(x + 1, y, "7"); c.px(x, y + 1, "7")
    c.ellipse(16, 8, 5.5, 5.5, "4")
    c.ellipse(16, 9.5, 3.5, 2.5, "d")
    c.rect(12, 7, 20, 7, "e")
    c.px(14, 8, "f"); c.px(18, 8, "f")
    c.rect(15, 11, 17, 11, "e")
    c.outline("f")
    for x0 in (2, 28):                       # stink lines
        for y in range(2, 9):
            c.px(x0 + (y // 2) % 2, y, "7")
    return c


def rougarou():
    """Hunched wolf-headed figure in a ragged coat, yellow eyes."""
    c = Canvas(32, 32)
    c.rect(11, 23, 14, 29, "c"); c.rect(18, 23, 21, 29, "c")
    c.rect(10, 30, 14, 31, "f"); c.rect(18, 30, 22, 31, "f")
    c.ellipse(16, 18, 8.5, 8, "e")            # ragged coat
    for x in range(9, 24, 3):
        c.rect(x, 25, x + 1, 26, "e")
    c.rect(5, 13, 8, 24, "e"); c.rect(24, 13, 27, 24, "e")
    for x in (4, 6, 8):
        c.px(x, 25, "1")
    for x in (24, 26, 28):
        c.px(x, 25, "1")
    c.ellipse(16, 15, 3, 5, "c")
    for i in range(5):                        # tall ears
        c.rect(10 + i // 2, i, 12, i, "c")
        c.rect(20, i, 22 - i // 2, i, "c")
    c.ellipse(16, 7, 6, 5, "c")
    c.rect(13, 9, 19, 12, "c")                # long snout
    c.rect(14, 12, 18, 12, "b")
    c.rect(15, 9, 17, 9, "f")
    c.px(13, 6, "5"); c.px(19, 6, "5")        # yellow eyes
    c.px(14, 13, "1"); c.px(16, 13, "1"); c.px(18, 13, "1")
    c.outline("f")
    return c


def lizard_man():
    """Green scaly humanoid with red eyes and three-fingered hands."""
    c = Canvas(32, 32)
    c.rect(11, 22, 14, 29, "7"); c.rect(18, 22, 21, 29, "7")
    c.rect(9, 30, 14, 31, "6"); c.rect(18, 30, 23, 31, "6")
    c.rect(22, 25, 27, 26, "7"); c.rect(26, 27, 29, 28, "7")   # tail
    c.rect(6, 12, 8, 24, "7"); c.rect(24, 12, 26, 24, "7")
    for x in (5, 7, 9):
        c.px(x, 25, "6"); c.px(x, 26, "6")
    for x in (23, 25, 27):
        c.px(x, 25, "6"); c.px(x, 26, "6")
    c.ellipse(16, 17, 7.5, 7.5, "7")
    c.ellipse(16, 18, 3.5, 5.5, "5")          # pale belly
    for y in range(13, 23, 2):
        c.px(16, y, "6")
    for x, y in ((11, 13), (21, 15), (12, 20), (20, 21), (10, 17), (22, 18)):
        c.px(x, y, "6")
    c.ellipse(16, 7, 5.5, 5, "7")
    c.rect(12, 9, 20, 10, "7")
    c.rect(12, 11, 20, 11, "6")               # mouth line
    c.rect(13, 5, 14, 6, "2"); c.rect(18, 5, 19, 6, "2")   # red eyes
    c.px(16, 2, "6"); c.px(16, 3, "6")        # head ridge
    c.outline("f")
    return c


def icon(big):
    """Half-size copy of a 32x32 portrait for the Field Journal list."""
    from collections import Counter
    c = Canvas(big.w // 2, big.h // 2)
    for y in range(c.h):
        for x in range(c.w):
            block = [big.p[2 * y + dy][2 * x + dx] for dy in (0, 1) for dx in (0, 1)]
            solid = [b for b in block if b not in (".", "f")]
            if solid:
                c.p[y][x] = Counter(solid).most_common(1)[0][0]
            elif any(b == "f" for b in block):
                c.p[y][x] = "f"
    return c


def main():
    out = ["// GENERATED by tools/build_art.py - placeholder art.", "namespace Art {"]
    for name, fn in (("CAMPER", camper), ("FISHERMAN", fisherman), ("KID", kid), ("RANGER", ranger),
                     ("GUIDE", guide), ("STORYTELLER", storyteller), ("TEEN", teen), ("WARDEN", warden)):
        out.append(f"    export const {name} = {fn().literal()}")
    for name, fn in (("PLAYER", player), ("TRACKS", tracks), ("BIGFOOT", bigfoot),
                     ("DOGMAN", dogman), ("THUNDERBIRD", thunderbird),
                     ("SKUNK_APE", skunk_ape), ("ROUGAROU", rougarou), ("LIZARD_MAN", lizard_man)):
        out.append(f"    export const {name} = {fn().literal()}")
        if name not in ("PLAYER", "TRACKS"):
            out.append(f"    export const {name}_ICON = {icon(fn()).literal()}")
    out.append("}")
    open(os.path.join(ROOT, "art.ts"), "w").write("\n".join(out) + "\n")
    print("wrote art.ts")


if __name__ == "__main__":
    main()
