"""Cryptid Stack: team up on one wide board, or compete on two."""
import os
import random
from array import array
from pathlib import Path

import pygame
from arcade_input import Controls

import settings
from stack import ROWS, SHAPES, Game, Piece

W, H, CELL = 640, 360, 16
BOARD_W, BOARD_H = settings.COLUMNS * CELL, ROWS * CELL
LEFT, TOP = (W - BOARD_W) // 2, 26
GAP = 24                # between the two boards of Compete
NIGHT, WELL, LINE = (18, 24, 44), (8, 10, 22), (24, 29, 50)
WHITE, GREY, GOLD, BLACK = (245, 245, 235), (160, 168, 190), (255, 214, 90), (15, 15, 20)
PLAYER = [(255, 150, 40), (70, 220, 255)]       # orange and light blue
FIRST_REPEAT, REPEAT = 0.18, 0.05               # holding left or right
SIT_OUT = 25                                    # seconds without a button

# Each piece is a cryptid: its name and color
CRYPTIDS = {
    "I": ("Lake Monster", (50, 170, 110)),
    "O": ("Bigfoot", (150, 95, 55)),
    "T": ("Mothman", (120, 90, 190)),
    "S": ("Chupacabra", (150, 190, 60)),
    "Z": ("Jersey Devil", (205, 60, 70)),
    "J": ("Kraken", (60, 105, 215)),
    "L": ("Yeti", (205, 220, 235)),
}

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Cryptid Stack")
pygame.mouse.set_visible(False)
clock = pygame.time.Clock()
small, medium, big = (pygame.font.Font(None, size) for size in (24, 34, 72))
controls = Controls()
save_file = Path(os.environ.get("ARCADE_SAVE_DIR", ".")) / "best.txt"
speeds = [1, 1]         # what each player picked, in settings.SPEEDS
wins = [0, 0]           # in Compete, until the game is closed
words = {}


def write(text, font, x, y, color=WHITE):
    """Centered text. Each picture of a text is made once and kept."""
    key = (text, font, color)
    if key not in words:
        if len(words) > 200:
            words.clear()
        words[key] = font.render(text, True, color)
    screen.blit(words[key], (x - words[key].get_width() // 2, y))


def make_sounds():
    if not pygame.mixer.get_init():
        return {}
    rate, _, channels = pygame.mixer.get_init()

    def tune(notes, volume=2600):
        samples = array("h")
        for pitch, seconds in notes:
            count = int(rate * seconds)
            for i in range(count):
                wave = 1 if (i * pitch / rate) % 1 < 0.5 else -1
                samples.extend([int(wave * volume * (1 - i / count))] * channels)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    return {
        "turn": tune([(520, 0.04)], 1300),
        "land": tune([(130, 0.07)]),
        "rows": tune([(523, 0.07), (659, 0.07), (784, 0.14)]),
        "team": tune([(523, 0.07), (659, 0.07), (784, 0.07), (1047, 0.2)]),
        "level": tune([(392, 0.08), (523, 0.08), (659, 0.08), (1047, 0.22)]),
        "over": tune([(392, 0.18), (330, 0.18), (262, 0.18), (196, 0.4)]),
    }


def draw_tile(kind):
    """One square of a cryptid. Every kind has its own face, not only its own color."""
    color = CRYPTIDS[kind][1]
    tile = pygame.Surface((CELL, CELL))
    tile.fill([c * 6 // 10 for c in color])
    pygame.draw.rect(tile, color, (1, 1, 13, 13))
    pygame.draw.line(tile, [min(255, c + 45) for c in color], (1, 1), (13, 1))
    eyes = {"T": (255, 60, 60), "Z": (255, 225, 80)}.get(kind, WHITE)
    if kind == "I":                                     # one big eye
        pygame.draw.circle(tile, WHITE, (7, 7), 4)
        pygame.draw.rect(tile, BLACK, (7, 6, 2, 3))
        return tile
    if kind == "O":                                     # face under the fur
        pygame.draw.rect(tile, (215, 165, 115), (3, 5, 9, 7))
    if kind == "J":                                     # tentacles
        for x in (2, 6, 10):
            pygame.draw.rect(tile, (150, 185, 255), (x, 10, 2, 4))
    if kind == "L":                                     # blue face
        pygame.draw.rect(tile, (90, 140, 200), (3, 4, 9, 6))
    if kind == "Z":                                     # horns
        pygame.draw.line(tile, WHITE, (2, 1), (4, 4), 2)
        pygame.draw.line(tile, WHITE, (12, 1), (10, 4), 2)
    for x in (4, 9):
        pygame.draw.rect(tile, eyes, (x, 6, 2 + (kind == "T"), 3))
        if eyes == WHITE:
            tile.set_at((x, 7), BLACK)
            tile.set_at((x, 8), BLACK)
    if kind == "S":                                     # fangs
        pygame.draw.line(tile, BLACK, (4, 11), (10, 11))
        pygame.draw.line(tile, WHITE, (5, 11), (5, 13))
        pygame.draw.line(tile, WHITE, (9, 11), (9, 13))
    if kind == "O":
        pygame.draw.line(tile, BLACK, (5, 11), (9, 11))
    return tile.convert()


def draw_background():
    """The forest at night, drawn once."""
    picture = pygame.Surface((W, H)).convert()
    picture.fill(NIGHT)
    dice = random.Random(7)
    for _ in range(90):
        picture.set_at((dice.randrange(W), dice.randrange(230)), GREY)
    pygame.draw.circle(picture, (225, 225, 205), (590, 34), 18)
    pygame.draw.circle(picture, NIGHT, (582, 29), 16)
    for color, low, high in (((22, 34, 54), 100, 150), ((16, 40, 44), 45, 90)):
        for x in range(-10, W + 20, 22):
            tall = dice.randint(low, high)
            for part in range(3):
                y = H - tall + part * tall // 4
                wide = 9 + part * 6
                pygame.draw.polygon(picture, color, [(x, y), (x - wide, y + tall // 2), (x + wide, y + tall // 2)])
    return picture


sounds = make_sounds()
tiles = {kind: draw_tile(kind) for kind in SHAPES}
background = draw_background()
boards = {}     # the landed blocks of each board, drawn again only when they change


def empty_board(columns):
    picture = pygame.Surface((columns * CELL, BOARD_H)).convert()
    picture.fill(WELL)
    for x in range(1, columns):
        pygame.draw.line(picture, LINE, (x * CELL, 0), (x * CELL, BOARD_H))
    for y in range(1, ROWS):
        pygame.draw.line(picture, LINE, (0, y * CELL), (columns * CELL, y * CELL))
    return picture


def play(name):
    if name in sounds:
        sounds[name].play()


def load_best():
    try:
        return int(save_file.read_text())
    except (OSError, ValueError):
        return 0


def save_best(score):
    try:
        save_file.write_text(str(score))
    except OSError:
        pass


def outline(cells, color, left, top, width):
    """A line around the whole piece, not around each square."""
    here = set(cells)
    for x, y in cells:
        px, py = left + x * CELL, top + y * CELL
        if (x, y - 1) not in here:
            screen.fill(color, (px, py, CELL, width))
        if (x, y + 1) not in here:
            screen.fill(color, (px, py + CELL - width, CELL, width))
        if (x - 1, y) not in here:
            screen.fill(color, (px, py, width, CELL))
        if (x + 1, y) not in here:
            screen.fill(color, (px + CELL - width, py, width, CELL))


def draw_piece(cells, kind, color, left, top):
    for x, y in cells:
        screen.blit(tiles[kind], (left + x * CELL, top + y * CELL))
    outline(cells, color, left, top, 2)


def draw_panel(game, number, x):
    """A player's side of the screen."""
    color = PLAYER[number]
    write(f"Player {number + 1}", medium, x, 70, color)
    player = game.players.get(number)
    if not player:
        write("Press A", small, x, 130)
        write("to join!", small, x, 152)
        return
    write("Next", small, x, 106, GREY)
    piece = Piece(player.next, 0, 0)
    wide = max(cx for cx, _ in piece.shape) + 1
    top = 130 - (CELL if player.next == "I" else 0)
    draw_piece(piece.cells(), piece.kind, color, x - wide * CELL // 2, top)
    write(CRYPTIDS[player.next][0], small, x, 170)
    write(settings.SPEEDS[player.speed][0], small, x, 194, GREY)
    write("A: turn", small, x, 300)
    write("B: faster", small, x, 322)


def draw_board(game, left):
    """One board with its landed blocks, shadows and falling pieces."""
    slot = min(game.players, default=0) if game.compete else 0
    seen, board = boards.get(slot, (None, None))
    if seen != (game, game.version):
        board = empty_board(game.columns)
        for y, row in enumerate(game.grid):
            for x, block in enumerate(row):
                if block:
                    board.blit(tiles[block[0]], (x * CELL, y * CELL))
        boards[slot] = ((game, game.version), board)
    wide = game.columns * CELL
    screen.fill(PLAYER[slot] if game.compete else GREY, (left - 3, TOP - 3, wide + 6, BOARD_H + 6))
    screen.blit(board, (left, TOP))
    screen.set_clip((left, TOP, wide, BOARD_H))
    if game.clearing and int(game.clear_left * 14) % 2 == 0:
        for y in game.clearing:
            screen.fill(WHITE, (left, TOP + y * CELL, wide, CELL))
    falling = [p for p in game.players.values() if not (game.clearing and p is game.spawn_after)]
    for player in falling:
        shadow = player.piece.cells(0, game.shadow(player.piece))
        outline(shadow, [c * 6 // 10 for c in PLAYER[player.number]], left, TOP, 2)
    for player in falling:
        draw_piece(player.piece.cells(), player.piece.kind, PLAYER[player.number], left, TOP)
    screen.set_clip(None)


def draw_games(games, message, best):
    """The team game has one board, compete has one for each player."""
    screen.blit(background, (0, 0))
    game = games[0]
    if game.compete:
        wide = game.columns * CELL
        draw_board(games[0], W // 2 - GAP // 2 - wide)
        draw_board(games[1], W // 2 + GAP // 2)
        write(f"Time {clock_text(max(g.time for g in games))}", small, W // 2 - 60, 5, GOLD)
        write(f"Level {max(g.level for g in games)}", small, W // 2 + 60, 5)
        side = (W // 2 - GAP // 2 - wide) // 2
        for number, x in ((0, side), (1, W - side)):
            draw_panel(games[number], number, x)
            write(f"Rows {games[number].rows}", small, x, 218)
    else:
        draw_board(game, LEFT)
        write(f"Score {game.score}", small, W // 2 - 80, 5, GOLD)
        write(f"Rows {game.rows}", small, W // 2 + 20, 5)
        write(f"Level {game.level}", small, W // 2 + 95, 5)
        write(f"Best {max(best, game.score)}", small, LEFT // 2, 24, GREY)
        draw_panel(game, 0, LEFT // 2)
        draw_panel(game, 1, W - LEFT // 2)
    if message:
        screen.fill(BLACK, (W // 2 - 110, TOP + 54, 220, 36))
        write(message, medium, W // 2, TOP + 60, GOLD)


def clock_text(seconds):
    return f"{int(seconds) // 60}:{int(seconds) % 60:02}"


def frame():
    """Show the picture and read the buttons. Returns the seconds since the last one."""
    pygame.display.flip()
    dt = min(clock.tick(60) / 1000, 0.05)
    controls.update(pygame.event.get())
    return dt


def title(best, compete):
    """Pick the game and speeds, then wait for A. Returns (who plays, compete), or None to leave."""
    ready = [True, False]
    while not controls.quit:
        frame()
        for number in (0, 1):
            buttons = controls.players[number]
            if not ready[number]:
                if any(buttons.pressed(b) for b in ("a", "left", "right", "up", "down")):
                    ready[number] = True
                    play("turn")
                continue
            if buttons.pressed("up") or buttons.pressed("down"):
                compete = not compete
                play("turn")
            step = buttons.pressed("right") - buttons.pressed("left")
            if step:
                speeds[number] = max(0, min(len(settings.SPEEDS) - 1, speeds[number] + step))
                play("turn")
            if buttons.pressed("a") and (all(ready) or not compete):
                return [n for n in (0, 1) if ready[n]], compete
            if buttons.pressed("b"):
                if number == 0:
                    return None
                ready[1] = False
        screen.blit(background, (0, 0))
        write("Cryptid Stack", big, W // 2, 14, GOLD)
        for i, kind in enumerate(SHAPES):
            piece = Piece(kind, 0, 0)
            draw_piece(piece.cells(), kind, BLACK, 58 + i * 78, 72)
        for name, picked, x in (("Team up", not compete, 230), ("Compete", compete, 410)):
            if picked:
                screen.fill(GOLD, (x - 74, 116, 148, 36))
            write(name, medium, x, 123, BLACK if picked else GREY)
        about = "Last one still stacking wins!" if compete else "Fill whole rows together!"
        write(f"{about}   (Up or down: change)", small, W // 2, 160)
        for number, x in ((0, 170), (1, 470)):
            screen.fill(PLAYER[number], (x - 122, 188, 244, 88))
            screen.fill(WELL, (x - 119, 191, 238, 82))
            write(f"Player {number + 1}", medium, x, 199, PLAYER[number])
            if ready[number]:
                write(f"<  {settings.SPEEDS[speeds[number]][0]}  >", medium, x, 226)
                write("Left or right: speed", small, x, 252, GREY)
            else:
                write("Press A to join", small, x, 234)
        start = "A: start" if all(ready) or not compete else "Compete needs 2 players"
        write(f"{start}     B: leave", medium, W // 2, 290)
        write(f"Team best {best}", small, W // 2, 325, GOLD)
    return None


def pause():
    """Returns False to stop the round."""
    screen.fill(BLACK, (W // 2 - 124, 120, 248, 110))
    write("Paused", medium, W // 2, 134, GOLD)
    write("A: go on", small, W // 2, 170)
    write("B: stop this game", small, W // 2, 194)
    while not controls.quit:
        frame()
        if controls.pressed("a") or controls.pressed("y"):
            return True
        if controls.pressed("b"):
            return False
    return False


class Hands:
    """Turns one player's buttons into moves."""

    def __init__(self, number):
        self.number = number
        self.buttons = controls.players[number]
        self.direction, self.repeat, self.idle = 0, 0.0, 0.0
        self.b_blocked = True       # B from the last screen shouldn't do anything

    def play(self, game, dt):
        """Returns True while B speeds the piece up."""
        buttons, number = self.buttons, self.number
        busy = buttons.x or any(buttons.held(b) for b in ("a", "b", "up", "down", "x"))
        self.idle = 0.0 if busy else self.idle + dt
        if buttons.pressed("a") and game.rotate(number):
            play("turn")
        if buttons.pressed("x") and game.rotate(number, -1):
            play("turn")
        if buttons.x != self.direction:
            self.direction, self.repeat = buttons.x, FIRST_REPEAT
            if buttons.x:
                game.move(number, buttons.x)
        elif buttons.x:
            self.repeat -= dt
            while self.repeat <= 0:
                self.repeat += REPEAT
                game.move(number, buttons.x)
        if not buttons.held("b"):
            self.b_blocked = False
        return buttons.held("b") and not self.b_blocked


def play_round(numbers, compete, best):
    """Returns the games: one for the team, or one for each player."""
    games = [Game(True), Game(True)] if compete else [Game()]
    for number in numbers:
        games[number if compete else 0].join(number, speeds[number])
    hands = [Hands(0), Hands(1)]
    message, message_left = "Go!", 1.0
    while not controls.quit and not any(game.over for game in games):
        draw_games(games, message, best)
        dt = frame()
        if controls.pressed("y") and not pause():
            break
        fast = set()
        for hand in hands:
            number = hand.number
            game = games[number if compete else 0]
            if number not in game.players:
                if hand.buttons.pressed("a") and not game.clearing:
                    game.join(number, speeds[number])
                    hand.idle = 0.0
                continue
            if hand.play(game, dt):
                fast.add(number)
            # Someone who walked away shouldn't bury the one still playing.
            if hand.idle > SIT_OUT and len(game.players) > 1 and not game.clearing:
                game.leave(number)
        for game in games:
            game.update(dt, fast)

        message_left -= dt
        if message_left <= 0:
            message = ""
        for game in games:
            for what, detail in game.events:
                if what == "rows":
                    count, team = detail
                    play("team" if team else "rows")
                    if not compete:
                        message = f"{count} ROWS!" if count > 1 else "TEAM ROW!" if team else "ROW!"
                        message_left = 1.0
                elif what == "level":
                    if game is games[0]:
                        play("level")
                    if not compete:
                        message, message_left = f"Level {detail}!", 1.2
                else:
                    play(what)
            game.events.clear()
    return games


def show_end(games, best):
    """Returns True to play again."""
    draw_games(games, "", best)
    game, color = games[0], GOLD
    if game.compete:
        if all(g.over for g in games):
            heading = "It's a tie!"
        else:
            winner = 1 if games[0].over else 0
            wins[winner] += 1
            heading, color = f"Player {winner + 1} wins!", PLAYER[winner]
        lines = [f"Time {clock_text(max(g.time for g in games))}",
                 f"Rows {games[0].rows} - {games[1].rows}",
                 f"Wins today {wins[0]} - {wins[1]}"]
    else:
        heading = "New best!" if game.score > best else "Great stacking!"
        lines = [f"Score {game.score}", f"Rows {game.rows}", f"Rows filled together {game.team_rows}"]
    screen.fill(color, (W // 2 - 152, 88, 304, 184))
    screen.fill(BLACK, (W // 2 - 149, 91, 298, 178))
    write(heading, medium, W // 2, 104, color)
    write(lines[0], medium, W // 2, 140)
    write(lines[1], small, W // 2, 174)
    write(lines[2], small, W // 2, 196)
    write("A: play again     B: title", small, W // 2, 238)
    waited = 0.0
    while not controls.quit:
        waited += frame()
        # Someone may still be pressing buttons for the round that just ended.
        if waited > 0.8:
            if controls.pressed("a"):
                return True
            if controls.pressed("b"):
                return False
    return False


def main():
    best = load_best()
    choice = title(best, False)
    while choice and not controls.quit:
        numbers, compete = choice
        games = play_round(numbers, compete, best)
        score = 0 if compete else games[0].score
        if score > best:
            save_best(score)
        again = any(game.over for game in games) and show_end(games, best)
        best = max(best, score)
        if not again:
            choice = title(best, compete)
        elif not compete:
            choice = sorted(games[0].players) or numbers, compete


main()
pygame.quit()
