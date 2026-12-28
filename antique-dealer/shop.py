"""The shop: customers come down three counters, and the dealer runs between them."""
import random

import pygame

import art
import deals
import settings
from engine import GOLD, GREEN, GREY, H, INK, PAPER, RED, W, WHITE

LANES = (86, 137, 188)          # the tops of the counters
START, END = 6, 246             # where customers come in, and where the counter ends
SHELF = 14


def money(amount):
    return f"-${-amount:,}" if amount < 0 else f"${amount:,}"


def sales_line(item):
    count = f"{item['sales']:,} sales" if item["sales"] else "recent sales"
    return f"{count}: {money(round(item['low']))} to {money(round(item['high']))}"


class Customer:
    def __init__(self, lane, piece, buying, look):
        self.lane, self.piece, self.buying, self.look = lane, piece, buying, look
        self.x, self.waiting, self.mood, self.leaving = float(START), 0.0, "calm", False


class Shop:
    PATIENCE = 9.0

    def __init__(self, g, items, state, rng=random):
        self.g, self.state, self.rng = g, state, rng
        self.items = {i["id"]: i for i in items}
        self.lane, self.y = 1, float(LANES[1])
        self.customers, self.hearts, self.deals = [], settings.HEARTS, []
        self.left = settings.CUSTOMERS + state["day"] - 1
        self.total = self.left
        self.next_in, self.time = 0.5, 0.0
        self.mood, self.mood_time = "calm", 0.0
        self.delivery = None
        self.seen = []
        self.room = self.draw_room()

    # ---- setting up ----

    def draw_room(self):
        s = pygame.Surface((W, H)).convert()
        s.fill((128, 74, 62))
        for x in range(0, W, 16):
            pygame.draw.line(s, (138, 84, 70), (x, 0), (x, H))
        pygame.draw.rect(s, (92, 58, 40), (0, 0, W, 16))
        pygame.draw.rect(s, art.WOOD_D, (0, 43, W, 5))
        pygame.draw.rect(s, art.WOOD_L, (0, 43, W, 1))
        pygame.draw.rect(s, (96, 62, 48), (0, 48, W, H))
        for y in range(48, H, 12):
            pygame.draw.line(s, (84, 52, 42), (0, y), (W, y))
        for y in LANES:
            pygame.draw.rect(s, INK, (0, y - 1, END + 30, 18))
            pygame.draw.rect(s, art.WOOD_L, (0, y, END + 29, 4))
            pygame.draw.rect(s, art.WOOD, (0, y + 4, END + 29, 12))
            for x in range(14, END + 20, 34):
                pygame.draw.rect(s, art.WOOD_D, (x, y + 6, 26, 7), 1)
        return s

    def new_customer(self):
        rng, state = self.rng, self.state
        number = self.total - self.left
        heavy = [p for p in state["stock"] if self.items[p["id"]]["heavy"]]
        taken = [c.piece for c in self.customers if c.buying]
        free = [p for p in state["stock"] if p not in taken]
        heavy = [p for p in heavy if p in free]
        if number == 2 and heavy:
            buying, piece = True, rng.choice(heavy)
        elif free and (len(state["stock"]) >= SHELF or rng.random() < 0.45):
            buying, piece = True, rng.choice(free)
        else:
            buying = False
            item = deals.pick_for_seller(list(self.items.values()), state["cash"], rng, self.seen)
            self.seen = (self.seen + [item["id"]])[-20:]
            piece = deals.make_piece(item, rng)
        lanes = [n for n in range(3) if all(c.x > 60 for c in self.customers if c.lane == n)]
        if not lanes:
            return False
        few = min(sum(c.lane == n for c in self.customers) for n in lanes)
        lane = rng.choice([n for n in lanes if sum(c.lane == n for c in self.customers) == few])
        used = {c.look for c in self.customers}
        look = rng.choice([n for n in range(len(art.LOOKS)) if n not in used] or [0])
        self.customers.append(Customer(lane, piece, buying, look))
        self.left -= 1
        self.g.play("bell")
        return True

    # ---- every frame ----

    def move(self, dt):
        self.time += dt
        self.mood_time = max(0.0, self.mood_time - dt)
        if not self.mood_time:
            self.mood = "calm"
        speed = settings.WALK_SPEED * (1 + 0.12 * (self.state["day"] - 1))
        for c in self.customers[:]:
            if c.leaving:
                c.x -= 90 * dt
                if c.x < -40:
                    self.customers.remove(c)
                continue
            ahead = min((o.x for o in self.customers if o.lane == c.lane and o.x > c.x and not o.leaving), default=END + 34)
            c.x = min(c.x + speed * dt, END, max(c.x, ahead - 34))
            if c.x >= END:
                c.waiting += dt
                if c.waiting > self.PATIENCE:
                    c.mood, c.leaving = "angry", True
                    self.hearts -= 1
                    self.feel("sad")
                    self.g.play("no")
        self.next_in -= dt
        waiting = sum(not c.leaving for c in self.customers)
        if self.left > 0 and self.hearts > 0 and (self.next_in <= 0 or not waiting):
            if waiting < 5 and self.new_customer():
                self.next_in = 3.0 if self.total - self.left == 1 else max(5.0, 10.5 - self.state["day"])

    def feel(self, mood, seconds=1.5):
        self.mood, self.mood_time = mood, seconds

    def hud(self):
        g = self.g
        g.write(f"Day {self.state['day']}", 10, 3, 17, WHITE)
        g.write(money(self.state["cash"]), 150, 2, 20, GOLD, "center")
        g.write(f"To come: {self.left}", 296, 3, 17, WHITE, "right")
        for i in range(settings.HEARTS):
            color = (236, 84, 84) if i < self.hearts else (70, 48, 40)
            x = 330 + i * 15
            pygame.draw.circle(g.screen, color, (x, 6), 3)
            pygame.draw.circle(g.screen, color, (x + 5, 6), 3)
            pygame.draw.polygon(g.screen, color, ((x - 3, 7), (x + 8, 7), (x + 2.5, 13)))

    def draw(self):
        g = self.g
        g.screen.blit(self.room, (0, 0))
        for i, piece in enumerate(self.state["stock"][:SHELF]):
            g.screen.blit(art.item(self.items[piece["id"]]["picture"], 0.5), (10 + i * 26, 19))
        for c in sorted(self.customers, key=lambda c: c.lane):
            y = LANES[c.lane]
            step = 1 + int(self.time * 5) % 2 if c.x < END or c.leaving else 0
            image = art.customer(c.look, step, 1.0, c.mood)
            if c.leaving:
                image = pygame.transform.flip(image, True, False)
            g.screen.blit(image, (int(c.x), y - 38))
            if not c.leaving:
                if c.buying:
                    pygame.draw.circle(g.screen, INK, (int(c.x) - 4, y - 30), 9)
                    pygame.draw.circle(g.screen, (120, 214, 130), (int(c.x) - 4, y - 30), 8)
                    g.write("$", int(c.x) - 4, y - 36, 20, INK, "center")
                else:
                    g.screen.blit(art.item(self.items[c.piece["id"]]["picture"], 0.5), (int(c.x) + 23, y - 23))
                if c.waiting:
                    self.patience(int(c.x) + 1, y - 44, 30, 1 - c.waiting / self.PATIENCE)
            # the counter hides their feet
            g.screen.blit(self.room, (max(0, int(c.x) - 4), y - 1), (max(0, int(c.x) - 4), y - 1, 60, 18))
        self.y += (LANES[self.lane] - self.y) * 0.35
        arms = "up" if self.mood == "happy" else "down"
        g.screen.blit(art.dealer(self.mood, 0.8, arms), (300, int(self.y) - 42))
        self.hud()

    def patience(self, x, y, width, full):
        pygame.draw.rect(self.g.screen, INK, (x - 1, y - 1, width + 2, 5))
        color = (90, 200, 100) if full > .5 else GOLD if full > .25 else (236, 84, 84)
        pygame.draw.rect(self.g.screen, color, (x, y, max(0, int(width * full)), 3))

    def front(self):
        """Who's first in line at the dealer's counter."""
        here = [c for c in self.customers if c.lane == self.lane and not c.leaving]
        return max(here, key=lambda c: c.x, default=None)

    def play(self):
        g = self.g
        while True:
            dt = g.frame()
            c = g.controls
            if c.pressed("up") and self.lane > 0 or c.pressed("down") and self.lane < 2:
                self.lane += c.pressed("down") - c.pressed("up")
                g.play("tick")
            self.move(dt)
            who = self.front()
            if c.pressed("a") and who:
                self.deal(who)
            self.draw()
            if who and not who.leaving:
                x, y = 276, LANES[self.lane] - 24
                pygame.draw.polygon(g.screen, GOLD, ((x, y), (x + 8, y - 5), (x + 8, y + 5)))
            if self.state["day"] == 1 and self.time < 14:
                g.panel(60, 50, 210, 18, INK)
                g.write("Stick: change counter    A: help them", 165, 53, 17, GOLD, "center")
            if not self.customers and (self.left <= 0 or self.hearts <= 0):
                return

    # ---- a deal ----

    def deal(self, who):
        who.waiting = 0.0
        piece, item = who.piece, self.items[who.piece["id"]]
        result = (self.sell if who.buying else self.buy)(who, piece, item)
        who.leaving, who.waiting = True, 0.0
        self.deals.append(result)
        self.g.store(week=self.state)
        self.explain(who, piece, item, result)

    def deal_screen(self, who, item, piece, speech, mood="calm"):
        """The big panel. Everybody else keeps coming, but slowly."""
        g = self.g
        self.draw()
        g.panel(8, 20, 296, 190)
        pygame.draw.rect(g.screen, (226, 206, 168), (16, 28, 84, 84), border_radius=5)
        g.screen.blit(art.item(item["picture"], 1.6), (20, 32))
        g.wrapped(item["name"], 108, 27, 190, 20, RED)
        g.write(piece["condition"], 58, 116, 17, GREY, "center")
        pygame.draw.rect(g.screen, WHITE, (108, 60, 188, 34), border_radius=5)
        pygame.draw.polygon(g.screen, WHITE, ((290, 90), (300, 98), (280, 92)))
        g.wrapped(speech, 114, 64, 178, 17, INK)
        g.screen.blit(art.customer(who.look, 0, 1.0, mood), (264, 96))

    def buy(self, who, piece, item):
        g, rng, state = self.g, self.rng, self.state
        floor = rng.uniform(0.28, 0.42)
        slider = rng.random() < 0.5
        prices = deals.choices(piece["value"], rng)
        top = deals.slider_top(piece["value"], state["cash"], rng)
        spot, held = top // 2, 0.0
        pick, looked, tries, note = 1, False, 2, ""
        speech = item["claim"]
        while True:
            dt = g.frame()
            self.move(dt * settings.WHILE_DEALING)
            c = g.controls
            if c.pressed("b") and not looked:
                looked = True
                g.play("tick")
            if slider:
                held = held + dt if c.x else 0.0
                if c.x:
                    # one step at first, then faster and faster
                    spot += c.x * top * min(0.55, 0.05 + held * 0.35) * dt
                    if c.pressed("left") or c.pressed("right"):
                        spot += c.x * max(1, top / 100)
                        g.play("tick")
                    spot = max(1, min(top, spot))
                offer = min(deals.nice(spot), state["cash"])
            else:
                step = c.pressed("right") - c.pressed("left")
                if step:
                    pick = (pick + step) % 3
                    g.play("tick")
                offer = prices[pick]
            if c.pressed("a"):
                if offer > state["cash"]:
                    note = "You don't have that much!"
                    g.play("no")
                else:
                    verdict = deals.judge(offer, piece["value"], floor)
                    if verdict != "refused":
                        state["cash"] -= offer
                        piece["paid"] = offer
                        state["stock"].append(piece)
                        g.play("cash" if verdict != "overpaid" else "no")
                        self.feel({"great": "happy", "fair": "calm", "overpaid": "sad"}[verdict], 4)
                        return {"what": "buy", "verdict": verdict, "price": offer}
                    tries -= 1
                    g.play("no")
                    if not tries:
                        self.feel("sad", 4)
                        return {"what": "buy", "verdict": "refused", "price": offer}
                    speech, note = f"{money(offer)}? That's an insult! Try again.", ""
            self.deal_screen(who, item, piece, speech, "angry" if tries < 2 else "calm")
            if looked:
                g.wrapped(item["clue"], 108, 98, 154, 17, GREEN)
            else:
                g.write("B: look closer", 108, 102, 17, GREEN)
            if looked and not note:
                g.write(f"Others: {money(round(item['low']))} to {money(round(item['high']))}", 16, 134, 20, INK)
            else:
                g.write(note or "What do you offer?", 16, 134, 20, RED if note else INK)
            if slider:
                x = 22 + int(268 * spot / top)
                pygame.draw.rect(g.screen, INK, (20, 162, 272, 8), border_radius=4)
                pygame.draw.rect(g.screen, GOLD, (22, 164, x - 22, 4), border_radius=2)
                pygame.draw.circle(g.screen, INK, (x, 166), 8)
                pygame.draw.circle(g.screen, RED, (x, 166), 6)
                g.write("$1", 20, 176, 17, GREY)
                g.write(money(top), 292, 176, 17, GREY, "right")
                g.write(money(offer), 256, 132, 26, RED, "right")
                g.write("Stick: slide    A: offer", 156, 193, 17, GREY, "center")
            else:
                self.buttons([money(p) for p in prices], pick, [p > state["cash"] for p in prices])
                g.write("Stick: choose    A: offer", 156, 193, 17, GREY, "center")

    def buttons(self, words, pick, dim=()):
        g, width = self.g, 280 // len(words)
        for i, word in enumerate(words):
            x = 16 + i * width
            pygame.draw.rect(g.screen, INK, (x, 156, width - 6, 30), border_radius=6)
            pygame.draw.rect(g.screen, GOLD if i == pick else WHITE, (x + 2, 158, width - 10, 26), border_radius=5)
            g.write(word, x + width // 2 - 3, 163, 26, GREY if dim and dim[i] else INK, "center")

    def sell(self, who, piece, item):
        g, rng, state = self.g, self.rng, self.state
        offer = deals.buyer_offer(piece["value"], rng)
        speech, options, pick = f"I'd love this! I'll give you {money(offer)}.", ["Sell", "Haggle", "No"], 0
        while True:
            dt = g.frame()
            self.move(dt * settings.WHILE_DEALING)
            c = g.controls
            step = c.pressed("right") - c.pressed("left")
            if step:
                pick = (pick + step) % len(options)
                g.play("tick")
            choice = options[pick] if c.pressed("a") else None
            if choice == "Haggle":
                more = deals.haggle(offer, rng)
                if more is None:
                    g.play("no")
                    self.feel("sad", 4)
                    return {"what": "sell", "verdict": "walked", "price": offer}
                offer, options, pick = more, ["Sell", "No"], 0
                speech = f"You drive a hard bargain. {money(offer)}, and that's final!"
                g.play("yes")
            elif choice == "Sell":
                state["cash"] += offer
                state["stock"].remove(piece)
                state["profit"] += offer - piece["paid"]
                good = offer >= piece["value"] * 0.8
                g.play("cash" if good else "no")
                self.feel("happy" if good else "sad", 4)
                if item["heavy"]:
                    self.delivery = {"piece": piece, "price": offer}
                return {"what": "sell", "verdict": "sold" if good else "cheap", "price": offer}
            elif choice == "No":
                good = offer < piece["value"] * 0.8
                self.feel("calm" if good else "sad", 4)
                return {"what": "sell", "verdict": "kept" if good else "missed", "price": offer}
            self.deal_screen(who, item, piece, speech)
            g.write(f"You paid {money(piece['paid'])}", 108, 100, 20, INK)
            g.write("Will you sell it?", 16, 134, 20)
            self.buttons(options, pick)
            g.write("Stick: choose    A: do it", 156, 193, 17, GREY, "center")

    SAY = {
        "great": ("What a deal!", GREEN), "fair": ("A fair price. Not much left for you.", INK),
        "overpaid": ("Ouch, you paid too much!", RED), "refused": ("Too low! They're leaving.", RED),
        "sold": ("Sold! Good price.", GREEN), "cheap": ("Sold, but too cheap!", RED),
        "walked": ("They walked out!", RED), "kept": ("Good call. That was too low.", GREEN),
        "missed": ("Hmm. That was a good offer.", RED),
    }

    def explain(self, who, piece, item, result):
        """What it's really worth, from the database."""
        g, time = self.g, 0.0
        words, color = self.SAY[result["verdict"]]
        while time < 9:
            time += g.frame()
            if time > 0.4 and g.controls.pressed("a"):
                return
            self.draw()
            g.panel(8, 20, 296, 190)
            g.write(words, 156, 28, 20, color, "center")
            pygame.draw.rect(g.screen, (226, 206, 168), (16, 48, 56, 56), border_radius=5)
            g.screen.blit(art.item(item["picture"], 1), (20, 52))
            y = g.wrapped(item["name"], 80, 50, 216, 20, RED)
            g.write({"antique": "A real antique", "vintage": "Vintage: old, but not antique",
                     "lookalike": "It only LOOKS antique!"}[item["kind"]], 80, y + 1, 17, GREY)
            if item["heavy"] and result["verdict"] in ("sold", "cheap"):
                g.write("It goes on the truck tonight!", 80, y + 16, 17, GREEN)
            pygame.draw.rect(g.screen, WHITE, (16, 110, 280, 76), border_radius=5)
            g.write("REAL ONLINE SALES", 24, 114, 17, GREY)
            g.write(f"Usual price: {money(round(item['median']))}", 24, 129, 26, INK)
            g.write(sales_line(item), 24, 150, 17, INK)
            g.write(f"This one ({piece['condition'].lower()}): about {money(piece['value'])}", 24, 167, 17, INK)
            verb = "Your offer" if result["what"] == "buy" else "Their offer"
            g.write(verb, 288, 114, 17, GREY, "right")
            g.write(money(result["price"]), 288, 129, 26, color, "right")
            g.write("A: next", 156, 193, 17, GREY, "center")
