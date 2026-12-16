#!/usr/bin/env python3
"""Build map.ts (tiles + tilemaps) from the text maps in tools/.

Edit a text map, then run:  python3 tools/build_map.py
Legend:
  .  grass          =  path          "  brush (Dogman)
  f  deep forest    ^  rocky ridge (Thunderbird)
  T  tree (wall)    ~  water (wall)  O  boulder (wall)
  R  cabin roof     #  cabin wall    W  cabin window   D  cabin door
Deep forest is where Bigfoot lives.
Southern swamp:
  ,  swamp grass    b  boardwalk     s  cypress swamp (Skunk Ape)
  y  bayou shallows (Rougarou)       r  marsh reeds (Lizard Man)
  C  cypress (wall) w  murky water (wall)
"""
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# (char, TS name, is_wall)
TILES = [
    (None, "BLANK", False),
    (".", "GRASS", False),
    ("=", "PATH", False),
    ('"', "BRUSH", False),
    ("f", "FOREST", False),
    ("^", "RIDGE", False),
    ("T", "TREE", True),
    ("~", "WATER", True),
    ("O", "BOULDER", True),
    ("R", "ROOF", True),
    ("#", "WALL", True),
    ("W", "WINDOW", True),
    ("D", "DOOR", False),
    (",", "MUDGRASS", False),
    ("b", "BOARDWALK", False),
    ("s", "SWAMP", False),
    ("y", "BAYOU", False),
    ("r", "MARSH", False),
    ("C", "CYPRESS", True),
    ("w", "MURK", True),
]

# (text file, TS function name)
MAPS = [
    ("pnw_forest.txt", "pnwForest"),
    ("southern_swamp.txt", "southernSwamp"),
]


def blank(c="."):
    return [[c] * 16 for _ in range(16)]


def speckle(base, dots, seed):
    rnd = random.Random(seed)
    g = blank(base)
    for color, chance in dots:
        for y in range(16):
            for x in range(16):
                if rnd.random() < chance:
                    g[y][x] = color
    return g


def disc(g, cx, cy, r, c):
    for y in range(16):
        for x in range(16):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                g[y][x] = c


def make_tiles():
    t = {}
    t["BLANK"] = blank(".")
    t["GRASS"] = speckle("7", [("6", 0.08)], 1)
    t["PATH"] = speckle("d", [("b", 0.10), ("e", 0.04)], 2)
    # brush: grass with tall blades
    g = blank("7")
    rnd = random.Random(3)
    for x in range(16):
        if rnd.random() < 0.7:
            top = rnd.randint(2, 9)
            for y in range(top, 16):
                g[y][x] = "6"
            g[top][x] = "5" if rnd.random() < 0.2 else "7"
    t["BRUSH"] = g
    t["FOREST"] = speckle("6", [("7", 0.06), ("e", 0.05), ("c", 0.05)], 4)
    t["RIDGE"] = speckle("b", [("d", 0.08), ("c", 0.07)], 5)
    # tree on forest-floor colour so it blends in both areas
    g = speckle("6", [("7", 0.05)], 6)
    for y in range(11, 16):
        g[y][7] = "e"
        g[y][8] = "e"
    disc(g, 7.5, 6.5, 7, "c")
    disc(g, 7.5, 6.5, 6, "6")
    disc(g, 6, 5, 3.2, "7")
    t["TREE"] = g
    g = speckle("8", [], 7)
    rnd = random.Random(7)
    for _ in range(5):
        y, x = rnd.randint(0, 15), rnd.randint(0, 12)
        for i in range(3):
            g[y][x + i] = "9"
    t["WATER"] = g
    g = speckle("b", [("d", 0.05)], 8)
    disc(g, 7.5, 8, 7, "c")
    disc(g, 7.5, 8, 6, "b")
    disc(g, 6, 6, 3, "d")
    t["BOULDER"] = g
    g = blank("2")
    for y in range(0, 16, 4):
        for x in range(16):
            g[y][x] = "e"
    t["ROOF"] = g
    g = blank("e")
    for y in range(3, 16, 4):
        for x in range(16):
            g[y][x] = "f"
    t["WALL"] = [r[:] for r in g]
    for y in range(4, 12):
        for x in range(4, 12):
            g[y][x] = "f" if x in (4, 11) or y in (4, 11) else "9"
    for x in range(4, 12):
        g[8][x] = "f"
    t["WINDOW"] = g
    g = [r[:] for r in t["WALL"]]
    for y in range(2, 16):
        for x in range(4, 12):
            g[y][x] = "4" if x in (4, 11) or y == 2 else "f"
    g[9][9] = "5"
    t["DOOR"] = g

    # ---- southern swamp
    t["MUDGRASS"] = speckle("7", [("6", 0.10), ("e", 0.06)], 11)
    g = blank("e")
    for y in range(16):
        for x in range(16):
            if y % 4 == 3:
                g[y][x] = "f"
            elif (x + 5 * (y // 4)) % 8 == 0:
                g[y][x] = "c"
            elif y % 4 == 0:
                g[y][x] = "d"
    t["BOARDWALK"] = g
    t["SWAMP"] = speckle("e", [("7", 0.10), ("c", 0.08), ("6", 0.05)], 12)
    g = speckle("6", [("9", 0.06), ("e", 0.03)], 13)
    for cx, cy in ((4, 4), (11, 10)):          # lily pads
        disc(g, cx, cy, 2.2, "7")
        g[cy][cx + 1] = "6"
    t["BAYOU"] = g
    g = blank("d")
    rnd = random.Random(14)
    for x in range(16):
        if rnd.random() < 0.6:
            top = rnd.randint(1, 8)
            for y in range(top, 16):
                g[y][x] = "7" if y > top + 1 else "e"
    t["MARSH"] = g
    g = speckle("e", [("7", 0.08), ("c", 0.06)], 15)
    for y in range(9, 16):                       # flared trunk
        w = 1 + (y - 9) // 2
        for x in range(8 - w, 8 + w + 1):
            g[y][x] = "c" if x in (8 - w, 8 + w) else "e"
    disc(g, 7.5, 5.5, 6.5, "c")
    disc(g, 7.5, 5.5, 5.5, "6")
    disc(g, 6, 4, 2.5, "7")
    for x in (3, 6, 10, 12):                     # hanging moss
        for y in range(8, 8 + (x % 4) + 2):
            g[y][x] = "b"
    t["CYPRESS"] = g
    g = speckle("8", [("c", 0.10), ("6", 0.04)], 16)
    rnd = random.Random(16)
    for _ in range(4):
        y, x = rnd.randint(0, 15), rnd.randint(0, 12)
        for i in range(3):
            g[y][x + i] = "6"
    t["MURK"] = g
    return t


def img_literal(rows, indent="        "):
    body = "\n".join(indent + " ".join(r) for r in rows)
    return "img`\n" + body + "\n    `"


def main():
    index = {c: i for i, (c, _, _) in enumerate(TILES) if c}
    walls = {c for c, _, wall in TILES if wall}
    art = make_tiles()

    out = ["// GENERATED by tools/build_map.py from the text maps in tools/ - edit those, not this file.",
           "namespace Tiles {"]
    for _, name, _ in TILES:
        out.append(f"    export const {name} = {img_literal(art[name])}")
    out.append("}")
    out.append("")
    out.append("namespace Maps {")
    size = None
    for fname, fn in MAPS:
        lines = [l.rstrip("\n") for l in open(os.path.join(HERE, fname)) if l.strip()]
        h = len(lines)
        w = len(lines[0])
        assert all(len(l) == w for l in lines), fname + ": map rows must all be the same length"
        assert size in (None, (w, h)), "all maps must be the same size"
        size = (w, h)
        data = bytes([w & 255, w >> 8, h & 255, h >> 8])
        data += bytes(index[c] for l in lines for c in l)
        wall_rows = [["2" if c in walls else "." for c in l] for l in lines]
        out.append(f"    export function {fn}(): tiles.TileMapData {{")
        out.append(f"        return tiles.createTilemap(hex`{data.hex()}`, {img_literal(wall_rows, '            ').replace(chr(10) + '    `', chr(10) + '        `')}, [")
        out.append("            " + ", ".join(f"Tiles.{n}" for _, n, _ in TILES))
        out.append("        ], TileScale.Sixteen)")
        out.append("    }")
        print(f"{fname}: {w}x{h}")
    out.insert(out.index("namespace Maps {") + 1, f"    export const WIDTH = {size[0]}")
    out.insert(out.index("namespace Maps {") + 2, f"    export const HEIGHT = {size[1]}")
    out.append("}")
    open(os.path.join(ROOT, "map.ts"), "w").write("\n".join(out) + "\n")
    print("wrote map.ts")


if __name__ == "__main__":
    main()
