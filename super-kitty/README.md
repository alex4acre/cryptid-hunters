# Super Kitty

A game for a four-year-old who can't read yet, for [Arcade Box](https://github.com/alex4acre/arcade-box).
Rascal Rat stole Kitty Town's rainbow. She makes her own hero kitty, follows the rat down the path,
and helps her friends. Every friend helped brings back one color. Then she finds out why he took it.

Everything is said out loud and shown in pictures. Nobody can lose, nothing is timed, and hints
appear when she waits or misses. Games get a little harder each time they are played again.

| Friend | Game | Buttons |
|---|---|---|
| Duck | Pick up the apples, then catch the rat | stick |
| Kitten | Run and jump over the roofs | stick, A |
| Puppy | Scrub, rinse and dry | stick |
| Bear | Tower of Hanoi, with pancakes | stick, A |
| Birds | Sing the song back | stick (A hears it again) |
| Owl | Find the pairs | stick, A |
| Bunny | Make the cupcake in the picture | stick, A |

**Hold B** goes back to the map, or from the map to the title.

## Changing it

- **Your own voice:** record over any file in `voice/`. `voice_lines.json` lists what each one says.
  For her kitty's name, record `voice/hello.ogg`: it is used for names that are spelled out.
- **Kitties, colors, capes and masks:** the lists at the top of `art.py`. A new color also needs its
  name in `voice_lines.json`.
- **The path:** `SPOTS` and `PATHS` in `worldmap.py`.
- **A new mini game:** a file in `games/` with `play(level)` that returns when she has won, one line in
  `games/__init__.py`, and a place on the path.

All pictures are drawn by `art.py`, and all sounds and music are made by `tools/make_sounds.py`
(the voice is SVOX Pico). Nothing is taken from another game or show.
