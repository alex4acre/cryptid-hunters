"""The screen, buttons, sound, leaning and pause menu, shared by all the games in the game."""
import functools
import json
import math
import os
from pathlib import Path

import pygame
from arcade_input import Controls

try:
    from arcade_motion import Motion
except ImportError:
    Motion = None               # an Arcade Box from before motion: the stick leans instead

W, H = 384, 216
INK, PAPER, WHITE = (38, 26, 30), (250, 240, 214), (255, 255, 250)
GOLD, GREEN, RED, GREY = (255, 206, 84), (52, 138, 74), (196, 56, 50), (128, 116, 108)
RATE = 22050


class ExitGame(Exception):
    pass


class ToTitle(Exception):
    pass


def lean_from(gravity, straight, right):
    """How far a Joy-Con leans: 0 as in straight, 1 as in right, -1 the other way.

    Both were measured while the player showed them, so it doesn't matter how it's held.
    """
    way = [r - s for r, s in zip(right, straight)]
    size = sum(w * w for w in way)
    return sum((g - s) * w for g, s, w in zip(gravity, straight, way)) / size if size else 0.0


class Lean:
    """Leaning with both hands. The stick always works too."""

    def __init__(self, controls):
        self.controls = controls
        self.motion = Motion(controls) if Motion else None
        self.gravity = {}
        self.poses = {}         # side: (straight, right)
        self.value = 0.0
        self.apart = 0.0        # how differently the two hands lean

    def arms(self):
        if not self.motion:
            return {}
        both = {"left": self.motion.left, "right": self.motion.right}
        return {side: arm for side, arm in both.items() if arm}

    def missing(self):
        here = self.arms()
        return [side for side in self.poses if side not in here]

    def update(self, dt):
        if self.motion:
            self.motion.update()
        arms = self.arms()
        for side, arm in arms.items():
            now = [float(v) for v in arm.accel]
            size = math.sqrt(sum(v * v for v in now))
            if 0.6 < size < 1.5:                    # in a jerk it isn't gravity
                now = [v / size for v in now]
                old = self.gravity.get(side, now)
                k = min(1.0, dt * 9)
                self.gravity[side] = [o + (n - o) * k for o, n in zip(old, now)]
        leans = [max(-1.4, min(1.4, lean_from(self.gravity[s], *self.poses[s])))
                 for s in self.poses if s in arms and s in self.gravity]
        self.apart = abs(leans[0] - leans[1]) if len(leans) == 2 else 0.0
        hands = sum(leans) / len(leans) if leans else 0.0
        if abs(hands) < 0.08:
            hands = 0.0
        self.value = max(-1.0, min(1.0, hands + self.controls.x))


def _sound(notes, volume=0.3, shape="soft"):
    """Notes are (pitch, start, length). Made once, when the game starts."""
    import numpy as np
    n = int(RATE * max(s + l for _, s, l in notes)) + 1
    out = np.zeros(n)
    for pitch, start, length in notes:
        a, m = int(start * RATE), int(length * RATE)
        t = np.arange(m) / RATE
        if shape == "noise":
            wave = np.random.default_rng(3).uniform(-1, 1, m) * np.exp(-t * pitch)
        elif shape == "horn":
            wave = np.sign(np.sin(2 * np.pi * pitch * t)) * .5
        else:
            wave = (np.sin(2 * np.pi * pitch * t) + .35 * np.sin(4 * np.pi * pitch * t)) * np.exp(-t * 5)
        out[a:a + m] += wave * np.minimum(1, t * 300) * np.minimum(1, (length - t) * 100)
    out = (np.clip(out * volume, -1, 1) * 32000).astype("<i2")
    rate, _, channels = pygame.mixer.get_init()
    return pygame.mixer.Sound(buffer=np.repeat(out, channels).tobytes())


def _music():
    """An easygoing shuffle, written for this game."""
    beat, notes = 0.32, []
    chords = ((131, 330, 392), (110, 262, 330), (147, 349, 440), (98, 294, 349)) * 2
    tune = (659, 0, 784, 659, 523, 0, 587, 659, 698, 659, 587, 0, 494, 587, 523, 0,
            784, 0, 880, 784, 659, 523, 587, 0, 698, 587, 494, 587, 523, 0, 523, 0)
    for i, (bass, one, two) in enumerate(chords):
        at = i * 4 * beat
        notes += [(bass, at, .4), (bass * 1.5, at + 2 * beat, .4)]
        for k in (1, 3):
            notes += [(one, at + k * beat, .2), (two, at + k * beat, .2)]
    for i, pitch in enumerate(tune):
        if pitch:
            notes.append((pitch, i * beat + (beat * .15 if i % 2 else 0), .3))
    notes.append((131, 32 * beat - .01, .01))
    return _sound(notes, .13)


class Engine:
    def __init__(self):
        pygame.mixer.pre_init(RATE, -16, 1, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
        pygame.display.set_caption("Going, Going, Gone Antiques")
        pygame.mouse.set_visible(False)
        self.clock = pygame.time.Clock()
        self.controls = Controls()
        self.lean = Lean(self.controls)
        self.fonts = {n: pygame.font.Font(None, n) for n in (17, 20, 26, 40)}
        self.folder = Path(os.environ.get("ARCADE_SAVE_DIR", "."))
        self.sounds, self.music_on = {}, True
        self._quiet = False
        if pygame.mixer.get_init():
            try:
                self.sounds = {
                    "yes": _sound(((988, 0, .1), (1319, .08, .4))),
                    "cash": _sound(((1568, 0, .1), (2093, .07, .5), (2637, .1, .4)), .22),
                    "no": _sound(((196, 0, .16), (147, .15, .3)), .4),
                    "tick": _sound(((880, 0, .03),), .15),
                    "bump": _sound(((18, 0, .25),), .5, "noise"),
                    "crash": _sound(((7, 0, .7),), .5, "noise"),
                    "horn": _sound(((233, 0, .35), (294, 0, .35)), .16, "horn"),
                    "bell": _sound(((1760, 0, .5), (2217, .12, .5)), .15),
                    "music": _music(),
                }
            except (pygame.error, ImportError):
                self.sounds = {}
        self.save = self.load()
        self.music_on = self.save.get("music", True)
        if self.music_on:
            self.play_music()

    # saving
    def load(self):
        try:
            data = json.loads((self.folder / "save.json").read_text())
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def store(self, **changes):
        self.save.update(changes)
        try:
            new = self.folder / "save.new"
            new.write_text(json.dumps(self.save))
            new.replace(self.folder / "save.json")
        except OSError:
            pass

    # sound
    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    def play_music(self):
        if "music" in self.sounds:
            self.sounds["music"].stop()
            if self.music_on:
                self.sounds["music"].play(-1)

    # drawing
    @functools.lru_cache(maxsize=600)
    def text(self, words, size=17, color=INK):
        return self.fonts[size].render(words, True, color)

    def write(self, words, x, y, size=17, color=INK, align="left", shadow=None):
        image = self.text(words, size, color)
        x -= {"left": 0, "center": image.get_width() // 2, "right": image.get_width()}[align]
        if shadow:
            self.screen.blit(self.text(words, size, shadow), (x + 1, y + 1))
        self.screen.blit(image, (x, y))

    @functools.lru_cache(maxsize=200)
    def lines(self, words, size, width):
        out, line = [], ""
        for word in words.split():
            longer = f"{line} {word}".strip()
            if line and self.fonts[size].size(longer)[0] > width:
                out.append(line)
                line = word
            else:
                line = longer
        return out + [line]

    def wrapped(self, words, x, y, width, size=17, color=INK, align="left"):
        for line in self.lines(words, size, width):
            self.write(line, x, y, size, color, align)
            y += self.fonts[size].get_height() + 1
        return y

    def panel(self, x, y, w, h, color=PAPER):
        pygame.draw.rect(self.screen, INK, (x - 2, y - 2, w + 4, h + 4), border_radius=7)
        pygame.draw.rect(self.screen, color, (x, y, w, h), border_radius=5)

    # one frame
    def frame(self):
        """Shows the picture, waits, reads the buttons. Returns the seconds that passed."""
        pygame.display.flip()
        passed = self.clock.tick(60)
        self.controls.update(pygame.event.get())
        dt = min(passed, 100) / 1000
        self.lean.update(dt)
        if self.controls.quit:
            raise ExitGame
        if not self._quiet:
            gone = self.lean.missing()
            if gone:
                self.pause(f"The {gone[0]} Joy-Con is gone")
                for side in self.lean.missing():        # still gone: play on without it
                    self.lean.poses.pop(side)
            elif self.controls.pressed("menu") or passed > 5000:
                self.pause()
        return dt

    def pause(self, title="Paused"):
        behind, row = self.screen.copy(), 0
        self._quiet = True
        if pygame.mixer.get_init():
            pygame.mixer.pause()
        try:
            while True:
                options = ["Resume", f"Music: {'on' if self.music_on else 'off'}"]
                if self.lean.arms():
                    options.append("Set up leaning")
                options += ["Back to title", "Exit game"]
                self.screen.blit(behind, (0, 0))
                self.panel(112, 26, 160, 34 + len(options) * 24, INK)
                self.write(title, W // 2, 34, 20, GOLD, "center")
                for i, option in enumerate(options):
                    if i == row:
                        pygame.draw.rect(self.screen, GOLD, (120, 54 + i * 24, 144, 21), border_radius=4)
                    self.write(option, W // 2, 58 + i * 24, 20, INK if i == row else WHITE, "center")
                self.frame()
                c = self.controls
                row = (row + c.pressed("down") - c.pressed("up")) % len(options)
                if c.pressed("b") or c.pressed("menu"):
                    return
                if c.pressed("a"):
                    choice = options[row]
                    if choice == "Resume":
                        return
                    if choice.startswith("Music"):
                        self.music_on = not self.music_on
                        self.store(music=self.music_on)
                    elif choice == "Set up leaning":
                        self.set_up_leaning(again=True)
                        return
                    elif choice == "Back to title":
                        raise ToTitle
                    else:
                        raise ExitGame
        finally:
            self._quiet = False
            if pygame.mixer.get_init():
                pygame.mixer.unpause()
                self.play_music()
            self.clock.tick()

    def set_up_leaning(self, again=False):
        """Learn what straight and leaning look like. B plays with the stick."""
        lean = self.lean
        if not lean.arms() or lean.poses.keys() == lean.arms().keys() and not again:
            return
        was, self._quiet = self._quiet, True
        lean.poses, straight, hint = {}, None, ""
        try:
            while lean.arms():
                self.screen.fill((58, 74, 92))
                self.panel(30, 18, 324, 180)
                self.write("Hold on with both hands!", W // 2, 28, 26, RED, "center")
                step = ("Hold your Joy-Cons in front of you, like you're carrying a big box." if straight is None
                        else "Now lean both of them to the RIGHT, as far as feels good.")
                y = self.wrapped(step, W // 2, 60, 290, 20, INK, "center")
                self.write("Then press A.", W // 2, y + 4, 20, GREEN, "center")
                self.write(hint, W // 2, y + 26, 17, RED, "center")
                self.write("Wrist straps on, and some room around you.", W // 2, 160, 17, GREY, "center")
                self.write("B: use the stick instead", W // 2, 178, 17, GREY, "center")
                self.frame()
                if self.controls.pressed("b"):
                    return
                if self.controls.pressed("a"):
                    now = {s: list(g) for s, g in lean.gravity.items() if s in lean.arms()}
                    if straight is None:
                        straight = now
                    else:
                        good = {s: (straight[s], g) for s, g in now.items()
                                if s in straight and math.dist(straight[s], g) > 0.2}
                        if good and len(good) == len(now):
                            lean.poses = good
                            self.play("yes")
                            return
                        hint, straight = "I hardly felt that. Let's try again.", None
        finally:
            self._quiet = was
