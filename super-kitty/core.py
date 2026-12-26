"""The parts every screen shares: the picture, the buttons, sound, talking and saving."""
import json
import math
import os
import random
from pathlib import Path

import pygame
from arcade_input import Controls

W, H = 480, 270
HERE = Path(__file__).resolve().parent
WHITE, INK, SUN = (255, 255, 255), (58, 38, 72), (255, 214, 64)
RAINBOW = [(240, 70, 80), (255, 150, 50), (255, 222, 70), (90, 200, 90), (90, 205, 245), (70, 105, 225), (165, 90, 215)]


class Quit(Exception):
    """The player is leaving the game."""


class GoBack(Exception):
    """B was held: back to the map (or from the map to the title)."""


pygame.mixer.pre_init(32000, -16, 2, 1024)
pygame.init()
screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Super Kitty")
pygame.mouse.set_visible(False)
clock = pygame.time.Clock()
controls = Controls()
LINES = json.loads((HERE / "voice_lines.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- saving

SAVE = Path(os.environ.get("ARCADE_SAVE_DIR", ".")) / "super-kitty.json"
NEW = {"look": None, "name": "", "helped": [], "plays": {}, "story": False, "done": False}


def load():
    data = json.loads(json.dumps(NEW))
    try:
        saved = json.loads(SAVE.read_text(encoding="utf-8"))
        data.update({k: v for k, v in saved.items() if k in NEW and isinstance(v, (type(NEW[k]), dict))})
    except (OSError, ValueError, AttributeError):
        pass
    return data


def store():
    try:
        temp = SAVE.with_suffix(".new")
        temp.write_text(json.dumps(state), encoding="utf-8")
        temp.replace(SAVE)
    except OSError:
        pass


state = load()

# ---------------------------------------------------------------- sound

_sounds = {}
_music = [None]
_voice_left = [0]       # frames until the voice is done
_queue = []


def _sound(folder, name):
    key = folder + "/" + name
    if key not in _sounds:
        _sounds[key] = None
        if pygame.mixer.get_init():
            try:
                _sounds[key] = pygame.mixer.Sound(str(HERE / (key + ".ogg")))
            except (pygame.error, OSError):
                pass
    return _sounds[key]


if pygame.mixer.get_init():
    pygame.mixer.set_num_channels(10)
    pygame.mixer.set_reserved(1)        # channel 0 is the voice


def sfx(name, volume=0.5):
    s = _sound("sounds", name)
    if s:
        s.set_volume(volume)
        s.play()


def music(name):
    if _music[0] == name or not pygame.mixer.get_init():
        return
    _music[0] = name
    try:
        pygame.mixer.music.load(str(HERE / "sounds" / (name + ".ogg")))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
    except pygame.error:
        pass


def say(*names, wait=False):
    """Read lines out loud. With wait, they come after what is being said now."""
    if not wait:
        _queue.clear()
        _voice_left[0] = 0
        if pygame.mixer.get_init():
            pygame.mixer.Channel(0).stop()
    _queue.extend(names)


def talking():
    return _voice_left[0] > 0 or bool(_queue)


def _voice_step():
    if _voice_left[0] > 0:
        _voice_left[0] -= 1
        if _voice_left[0] == 0 and not _queue and pygame.mixer.get_init():
            pygame.mixer.music.set_volume(0.3)
    elif _queue:
        s = _sound("voice", _queue.pop(0))
        if s:
            pygame.mixer.Channel(0).play(s)
            pygame.mixer.music.set_volume(0.1)
        _voice_left[0] = int((s.get_length() if s else 1.5) * 60) + 8


# ---------------------------------------------------------------- pictures

_fonts, _texts, _glows = {}, {}, {}


def text(words, size=20, color=WHITE, edge=INK):
    """Words as a picture, with an outline. Kept, so it is only made once."""
    key = (words, size, color, edge)
    if key not in _texts:
        if len(_texts) > 300:
            _texts.clear()
        if size not in _fonts:
            _fonts[size] = pygame.font.Font(None, size)
        font = _fonts[size]
        inside = font.render(words, True, color)
        o = 2 if edge else 0
        image = pygame.Surface((inside.get_width() + 2 * o, inside.get_height() + 2 * o), pygame.SRCALPHA)
        if edge:
            dark = font.render(words, True, edge)
            for dx, dy in ((0, 0), (0, 2), (0, 4), (2, 0), (4, 0), (2, 4), (4, 2), (4, 4)):
                image.blit(dark, (dx, dy))
        image.blit(inside, (o, o))
        _texts[key] = image.convert_alpha()
    return _texts[key]


def center(image, x, y):
    screen.blit(image, (int(x) - image.get_width() // 2, int(y) - image.get_height() // 2))


def feet(image, x, y):
    """Draw a picture so that it stands at x, y."""
    screen.blit(image, (int(x) - image.get_width() // 2, int(y) - image.get_height()))


def panel(rect, color=WHITE, edge=INK, radius=12, width=3):
    pygame.draw.rect(screen, color, rect, border_radius=radius)
    pygame.draw.rect(screen, edge, rect, width, border_radius=radius)


def button(letter, x, y):
    """A round button with its letter, bouncing a bit."""
    y += int(2.5 * math.sin(now() * 0.12))
    color = (70, 190, 90) if letter == "A" else (235, 90, 90)
    pygame.draw.circle(screen, INK, (int(x), int(y)), 13)
    pygame.draw.circle(screen, color, (int(x), int(y)), 11)
    center(text(letter, 22, WHITE, None), x, y + 1)


def arrow(x, y, dx, dy, color=SUN, size=10):
    pts = [(x + dx * size, y + dy * size), (x - dx * size * .6 - dy * size, y - dy * size * .6 + dx * size),
           (x - dx * size * .6 + dy * size, y - dy * size * .6 - dx * size)]
    pygame.draw.polygon(screen, color, pts)
    pygame.draw.polygon(screen, INK, pts, 2)


def subtitle(words):
    """What is being said, for the grown ups."""
    image = text(words, 25)
    if image.get_width() > W - 20:
        half = words.split()
        cut = len(half) // 2 + 1
        center(text(" ".join(half[:cut]), 25), W / 2, H - 36)
        center(text(" ".join(half[cut:]), 25), W / 2, H - 15)
    else:
        center(image, W / 2, H - 17)


class Bits:
    """Confetti, sparkles and splashes."""

    def __init__(self):
        self.all = []

    def burst(self, x, y, colors=RAINBOW, n=14, speed=3.0, gravity=0.12):
        for _ in range(n):
            a, s = random.random() * math.tau, speed * random.uniform(.3, 1)
            self.all.append([x, y, math.cos(a) * s, math.sin(a) * s - 1, gravity, random.randint(24, 50),
                             random.choice(colors), random.randint(2, 4)])
        del self.all[:-160]

    def rain(self):
        self.all.append([random.randrange(W), -5, random.uniform(-.5, .5), 1.4, .01, 190, random.choice(RAINBOW), 4])
        del self.all[:-160]

    def draw(self, ox=0):
        for b in self.all:
            b[0] += b[2]
            b[1] += b[3]
            b[3] += b[4]
            b[5] -= 1
            screen.fill(b[6], (int(b[0] - ox), int(b[1]), b[7], b[7]))
        self.all = [b for b in self.all if b[5] > 0]


# ---------------------------------------------------------------- one frame

_now = [0]
_hold = [0]


def now():
    return _now[0]


def frame(back=True):
    """Show what was drawn and wait for the next frame. Every loop calls this once."""
    if back:
        _hold[0] = _hold[0] + 1 if controls.held("b") else 0
        if _hold[0] > 8:        # a little ring fills up, so a stray press does nothing
            pygame.draw.circle(screen, INK, (W // 2, H // 2), 36)
            pygame.draw.arc(screen, SUN, (W // 2 - 32, H // 2 - 32, 64, 64), math.pi / 2,
                            math.pi / 2 + math.tau * min(1, _hold[0] / 60), 7)
            pygame.draw.polygon(screen, WHITE, [(W // 2 - 17, H // 2), (W // 2, H // 2 - 16), (W // 2 + 17, H // 2)])
            pygame.draw.rect(screen, WHITE, (W // 2 - 11, H // 2, 22, 13))
            pygame.draw.rect(screen, INK, (W // 2 - 3, H // 2 + 4, 6, 9))
    pygame.display.flip()
    clock.tick(60)
    controls.update(pygame.event.get())
    _now[0] += 1
    _voice_step()
    if controls.quit:
        raise Quit
    if back and _hold[0] > 60:
        _hold[0] = 0
        raise GoBack


def wipe():
    """Close a circle over the picture. The next screen simply starts."""
    old = screen.copy()
    for i in range(12):
        screen.blit(old, (0, 0))
        r = int(290 * (1 - (i + 1) / 12))
        pygame.draw.circle(screen, INK, (W // 2, H // 2), 300, 300 - r)
        frame(False)
    screen.fill(INK)


def tell(name, draw, subtitles=True):
    """Say one line while draw() paints. A goes on, once it had a moment."""
    say(name)
    age = 0
    while age < 12 or talking():
        draw()
        if subtitles:
            subtitle(LINES.get(name, ""))
        frame(False)
        age += 1
        if age > 25 and controls.pressed("a"):
            say()
            break
