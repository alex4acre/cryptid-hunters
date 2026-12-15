// Cryptid Hunters - prototype: Pacific Northwest forest.
//
// Explore with the arrow keys. Walking through deep forest, brush or rocky
// ridges can turn up tracks; follow them to find a cryptid. In an encounter,
// choose PHOTO, TRAP, HUNT, GEAR, SNEAK or LEAVE before it gets too alert and
// escapes. B opens the Field Journal. The ranger station restocks your gear.

namespace SpriteKind {
    export const Sign = SpriteKind.create()
    export const Overlay = SpriteKind.create()
}

const ST_BUSY = 0
const ST_EXPLORE = 1
const ST_ENCOUNTER = 2
const ST_GEAR = 3
const ST_JOURNAL = 4

const WALK_SPEED = 70
const MAX_TRAPS = 3
const TRACK_CHANCE = 6          // % per check while walking in a habitat
const TRAIL_LENGTH = 3          // signs before the trail goes cold

const ACTIONS = ["PHOTO", "TRAP", "HUNT", "GEAR", "SNEAK", "LEAVE"]
const DISTANCE_NAMES = ["", "CLOSE", "NEAR", "FAR"]

let state = ST_BUSY
let clout = 0
let traps = MAX_TRAPS
const cryptids = Data.cryptids()
const gear = Data.gear()

// ---------------------------------------------------------------- world setup
tiles.setCurrentTilemap(Maps.pnwForest())
scene.setBackgroundColor(6)
const player = sprites.create(Art.PLAYER, SpriteKind.Player)
player.z = 10
tiles.placeOnTile(player, tiles.getTileLocation(19, 25))
scene.cameraFollowSprite(player)
info.setScore(0)

// A full-screen image drawn on top of everything, used for the encounter
// screen, the dice and the Field Journal.
const overlay = sprites.create(image.create(160, 120), SpriteKind.Overlay)
overlay.setFlag(SpriteFlag.RelativeToCamera, true)
overlay.setFlag(SpriteFlag.Ghost, true)
overlay.z = 100
overlay.setPosition(80, 60)
let overlayVisible = false

function showOverlay() {
    overlay.setFlag(SpriteFlag.Invisible, false)
    overlayVisible = true
}

function hideOverlay() {
    overlay.setFlag(SpriteFlag.Invisible, true)
    overlayVisible = false
}

function say(text: string) {
    game.showLongText(text, DialogLayout.Bottom)
}

function freezePlayer() {
    controller.moveSprite(player, 0, 0)
    player.vx = 0
    player.vy = 0
}

function resumeExplore() {
    hideOverlay()
    controller.moveSprite(player, WALK_SPEED, WALK_SPEED)
    state = ST_EXPLORE
}

function sfx(good: boolean) {
    if (good) music.play(music.melodyPlayable(music.baDing), music.PlaybackMode.InBackground)
    else music.play(music.melodyPlayable(music.thump), music.PlaybackMode.InBackground)
}

// ---------------------------------------------------------------- dice
function drawDice(label: string, die: number, bonus: number, target: number, done: boolean, ok: boolean) {
    const img = overlay.image
    img.fillRect(30, 30, 100, 52, 1)
    img.drawRect(30, 30, 100, 52, 15)
    img.drawRect(31, 31, 98, 50, 15)
    img.print(label + " - need " + target + "+", 36, 35, 15, image.font5)
    // the d10
    img.fillRect(36, 44, 30, 26, done ? (ok ? 7 : 2) : 5)
    img.drawRect(36, 44, 30, 26, 15)
    const big = image.doubledFont(image.font8)
    const dieText = "" + die
    img.print(dieText, 36 + Math.idiv(30 - dieText.length * big.charWidth, 2), 49, 15, big)
    let sum = "d10"
    if (bonus > 0) sum = sum + " +" + bonus
    if (bonus < 0) sum = sum + " " + bonus
    img.print(sum, 72, 46, 15, image.font5)
    if (done) {
        img.print("= " + (die + bonus), 72, 55, 15, image.font8)
        img.print(ok ? "SUCCESS!" : "MISS", 72, 68, ok ? 7 : 2, image.font8)
    }
}

// Rolls a d10 + bonus against a target, showing the roll on screen.
function rollCheck(label: string, target: number, bonus: number): boolean {
    const wasVisible = overlayVisible
    if (!wasVisible) {
        overlay.image.fill(0)
        showOverlay()
    }
    for (let i = 0; i < 10; i++) {
        drawDice(label, randint(1, 10), bonus, target, false, false)
        music.play(music.tonePlayable(400 + i * 40, 20), music.PlaybackMode.InBackground)
        pause(70)
    }
    const die = randint(1, 10)
    const ok = die + bonus >= target
    drawDice(label, die, bonus, target, true, ok)
    sfx(ok)
    pause(1000)
    if (!wasVisible) hideOverlay()
    return ok
}

// ---------------------------------------------------------------- tracking
let sign: Sprite = null
let trailCryptid: Cryptid = null    // null = just ordinary wildlife
let trailHabitat: Image = null
let trailSteps = 0

function habitatAt(loc: tiles.Location): Image {
    if (tiles.tileAtLocationEquals(loc, Tiles.FOREST)) return Tiles.FOREST
    if (tiles.tileAtLocationEquals(loc, Tiles.BRUSH)) return Tiles.BRUSH
    if (tiles.tileAtLocationEquals(loc, Tiles.RIDGE)) return Tiles.RIDGE
    return null
}

function rarityWeight(rarity: string): number {
    if (rarity == "Common") return 8
    if (rarity == "Uncommon") return 4
    if (rarity == "Rare") return 2
    return 1
}

function pickCryptid(habitat: Image): Cryptid {
    let total = 0
    for (const c of cryptids) if (c.habitat == habitat) total += rarityWeight(c.rarity)
    if (total == 0) return null
    let r = randint(1, total)
    for (const c of cryptids) {
        if (c.habitat != habitat) continue
        r -= rarityWeight(c.rarity)
        if (r <= 0) return c
    }
    return null
}

function spawnSign(): boolean {
    const here = player.tilemapLocation()
    for (let tries = 0; tries < 40; tries++) {
        const col = here.column + randint(-5, 5)
        const row = here.row + randint(-4, 4)
        if (col < 1 || row < 1 || col >= Maps.WIDTH - 1 || row >= Maps.HEIGHT - 1) continue
        if (Math.abs(col - here.column) + Math.abs(row - here.row) < 3) continue
        const loc = tiles.getTileLocation(col, row)
        if (!tiles.tileAtLocationEquals(loc, trailHabitat)) continue
        sign = sprites.create(Art.TRACKS, SpriteKind.Sign)
        tiles.placeOnTile(sign, loc)
        sign.lifespan = 25000
        return true
    }
    return false
}

function startTrail(habitat: Image) {
    trailHabitat = habitat
    trailSteps = 0
    trailCryptid = Math.percentChance(30) ? null : pickCryptid(habitat)
    if (spawnSign()) player.sayText("Tracks!", 1200, true)
}

function endTrail() {
    if (sign) {
        const s = sign
        sign = null
        s.destroy()
    }
    trailCryptid = null
    trailHabitat = null
    trailSteps = 0
}

sprites.onDestroyed(SpriteKind.Sign, function (s: Sprite) {
    // only when tracks expire on their own (we clear `sign` before destroying it)
    if (s == sign) {
        sign = null
        endTrail()
        player.sayText("The trail went cold...", 1500, true)
    }
})

sprites.onOverlap(SpriteKind.Player, SpriteKind.Sign, function (p: Sprite, s: Sprite) {
    if (state != ST_EXPLORE || s != sign) return
    sign = null
    s.destroy()
    state = ST_BUSY
    freezePlayer()
    followTrail()
})

function followTrail() {
    trailSteps++
    const c = trailCryptid
    say(c ? c.clue : "Fresh tracks in the dirt...")
    const target = c ? c.spot : 3
    if (rollCheck("SPOT", target, trailSteps - 1)) {
        if (c) {
            startEncounter(c)
        } else {
            say("It's just a " + Data.wildlifeFor(trailHabitat) + ". Nothing strange here... this time.")
            endTrail()
            resumeExplore()
        }
        return
    }
    if (trailSteps >= TRAIL_LENGTH) {
        say("You lose the trail. Whatever it was, it's gone.")
        endTrail()
        resumeExplore()
        return
    }
    if (spawnSign()) {
        say("You can't see anything yet... but the trail goes on. (+1 to Spot)")
    } else {
        say("The trail fades into the undergrowth.")
        endTrail()
    }
    resumeExplore()
}

let atStation = false

game.onUpdateInterval(300, function () {
    if (state != ST_EXPLORE) return
    const loc = player.tilemapLocation()

    const onDoor = tiles.tileAtLocationEquals(loc, Tiles.DOOR)
    if (onDoor && !atStation) {
        atStation = true
        state = ST_BUSY
        freezePlayer()
        control.runInParallel(visitStation)
        return
    }
    if (!onDoor) atStation = false

    if (sign || (player.vx == 0 && player.vy == 0)) return
    const habitat = habitatAt(loc)
    if (habitat && Math.percentChance(TRACK_CHANCE)) startTrail(habitat)
})

function visitStation() {
    traps = MAX_TRAPS
    for (const g of gear) g.count = g.max
    say("RANGER STATION: Traps and gear restocked. Good luck out there!")
    // step the player off the door so it doesn't re-trigger straight away
    tiles.placeOnTile(player, tiles.getTileLocation(19, 25))
    resumeExplore()
}

// ---------------------------------------------------------------- encounter
let enc: Cryptid = null
let alertLevel = 0
let distance = 3        // 3 far, 2 near, 1 close
let gearBonus = 0
let penalty = 0
let menuIndex = 0
let gearIndex = 0

function distanceBonus(): number {
    return 3 - distance
}

function currentBonus(): number {
    return distanceBonus() + gearBonus - penalty
}

// The bonus for the roll being made now; gear bonuses and penalties are used up.
function takeBonus(): number {
    const b = currentBonus()
    gearBonus = 0
    penalty = 0
    return b
}

function startEncounter(c: Cryptid) {
    enc = c
    alertLevel = randint(10, 25)
    distance = 3
    gearBonus = 0
    penalty = 0
    menuIndex = 0
    const first = !c.seen
    c.seen = true
    endTrail()
    showOverlay()
    drawEncounter()
    if (first) say("Is that... a " + c.name.toUpperCase() + "?! It hasn't noticed you yet. New Field Journal entry!")
    else say("The " + c.name + " again! Stay calm...")
    state = ST_ENCOUNTER
}

function drawSceneBackground(img: Image, habitat: Image) {
    if (habitat == Tiles.RIDGE) {
        img.fillRect(0, 0, 160, 80, 9)
        img.fillCircle(130, 18, 9, 5)
        // jagged mountain peaks
        const peaks = [10, 44, 78, 110, 146]
        for (let x = 0; x < 160; x++) {
            let h = 0
            for (let i = 0; i < peaks.length; i++) {
                const ph = 44 - (i % 2) * 12 - Math.abs(x - peaks[i])
                if (ph > h) h = ph
            }
            if (h > 0) img.drawLine(x, 70 - h, x, 70, 11)
            if (h > 34) img.drawLine(x, 70 - h, x, 70 - h + (h - 34), 1)   // snow caps
        }
        img.fillRect(0, 62, 160, 18, 12)
    } else if (habitat == Tiles.FOREST) {
        img.fillRect(0, 0, 160, 80, 12)
        for (let x = 4; x < 160; x += 22) {
            img.fillRect(x + 6, 10, 6, 70, 14)
            img.fillCircle(x + 9, 14, 12, 6)
        }
        img.fillRect(0, 66, 160, 14, 6)
    } else {
        img.fillRect(0, 0, 160, 80, 8)
        img.fillCircle(30, 16, 7, 1)
        for (let x = 0; x < 160; x += 16) img.fillCircle(x + 8, 50, 14, 6)
        img.fillRect(0, 58, 160, 22, 7)
    }
}

function drawForegroundBrush(img: Image) {
    for (let x = 0; x < 160; x += 3) {
        const h = 6 + ((x * 13) % 9)
        img.fillRect(x, 80 - h, 2, h, (x % 2 == 0) ? 6 : 7)
    }
}

function drawCryptid(img: Image) {
    if (distance == 3) {
        img.drawTransparentImage(enc.silhouette, 64, 38)
        drawForegroundBrush(img)
    } else if (distance == 2) {
        img.drawTransparentImage(enc.art, 64, 34)
        drawForegroundBrush(img)
    } else {
        img.drawTransparentImage(enc.art.doubled(), 48, 12)
    }
}

function drawAlertBar(img: Image) {
    const f = image.font5
    img.fillRect(0, 0, 160, 19, 15)
    img.print(enc.name.toUpperCase(), 3, 2, 1, f)
    const dist = DISTANCE_NAMES[distance]
    img.print(dist, 157 - dist.length * f.charWidth, 2, 5, f)
    img.print("ALERT", 3, 11, 1, f)
    img.drawRect(36, 10, 121, 7, 1)
    const w = Math.min(119, Math.idiv(alertLevel * 119, 100))
    const col = alertLevel < 50 ? 5 : (alertLevel < 80 ? 4 : 2)
    if (w > 0) img.fillRect(37, 11, w, 5, col)
}

function actionHint(a: string): string {
    const b = currentBonus()
    const bonusText = b > 0 ? " (+" + b + ")" : (b < 0 ? " (" + b + ")" : "")
    if (a == "PHOTO") return "Need " + enc.photo + "+" + bonusText + "  +1 Clout"
    if (a == "TRAP") return "Need " + enc.trap + "+" + bonusText + "  Traps:" + traps
    if (a == "HUNT") return "Need " + enc.hunt + "+" + bonusText + "  Hardest!"
    if (a == "GEAR") return "Use an item from your pack"
    if (a == "SNEAK") return "Need " + enc.spot + "+" + bonusText + "  Get closer"
    return "Back away safely"
}

function drawPanel(img: Image) {
    img.fillRect(0, 80, 160, 40, 12)
    img.drawRect(0, 80, 160, 40, 1)
    if (state == ST_GEAR) {
        img.print("GEAR  (B: back)", 6, 82, 5, image.font5)
        for (let i = 0; i < gear.length; i++) {
            const g = gear[i]
            const y = 90 + i * 7
            const sel = i == gearIndex
            img.print((sel ? "> " : "  ") + g.name + " x" + g.count, 6, y, sel ? 5 : 1, image.font5)
        }
        img.print(gear[gearIndex].desc, 3, 112, 13, image.font5)
        return
    }
    for (let i = 0; i < ACTIONS.length; i++) {
        const x = 6 + (i % 3) * 52
        const y = 85 + Math.idiv(i, 3) * 11
        const sel = i == menuIndex
        if (sel) img.fillRect(x - 3, y - 2, 50, 10, 1)
        img.print(ACTIONS[i], x, y, sel ? 15 : 1, image.font8)
    }
    img.print(actionHint(ACTIONS[menuIndex]), 4, 109, 5, image.font5)
}

function drawEncounter() {
    if (!enc) return
    const img = overlay.image
    drawSceneBackground(img, enc.habitat)
    drawCryptid(img)
    drawAlertBar(img)
    drawPanel(img)
}

function raiseAlert(n: number) {
    alertLevel = Math.max(0, Math.min(100, alertLevel + n))
}

// Each action returns: 0 = turn used, 1 = encounter over, 2 = no turn used.
function actPhoto(): number {
    if (rollCheck("PHOTO", enc.photo, takeBonus())) {
        const first = !enc.photographed
        enc.photographed = true
        enc.photos++
        clout += 1
        raiseAlert(10)
        drawEncounter()
        if (first) say("CLICK! A clear photo! Field Journal entry unlocked. +1 Clout")
        else say("CLICK! Another great shot. +1 Clout")
    } else {
        raiseAlert(15)
        drawEncounter()
        say("Blurry! And the flash startled it.")
    }
    return 0
}

function actTrap(): number {
    if (traps <= 0) {
        say("You're out of traps! Restock at the ranger station.")
        return 2
    }
    traps--
    if (rollCheck("TRAP", enc.trap, takeBonus())) {
        enc.trapped++
        info.changeScoreBy(enc.trapReward)
        say("GOT IT! The " + enc.name + " is safely trapped. +" + enc.trapReward + " points")
        return 1
    }
    raiseAlert(20)
    drawEncounter()
    say("SNAP! The trap closes on nothing.")
    return 0
}

function actHunt(): number {
    if (rollCheck("HUNT", enc.hunt, takeBonus())) {
        enc.hunted++
        info.changeScoreBy(enc.huntReward)
        clout += 2
        say("A successful hunt! The " + enc.name + " is yours. +" + enc.huntReward + " points, +2 Clout")
        return 1
    }
    raiseAlert(30)
    drawEncounter()
    say("It dodges you with a terrifying roar!")
    return 0
}

function actSneak(): number {
    if (distance == 1) {
        say("You're as close as you dare to get.")
        return 2
    }
    if (rollCheck("SNEAK", enc.spot, takeBonus())) {
        distance--
        raiseAlert(5)
        drawEncounter()
        say("You creep closer... (+1 to your rolls)")
    } else {
        raiseAlert(15)
        drawEncounter()
        say("SNAP! A twig breaks under your boot.")
    }
    return 0
}

function useGear(g: Gear): number {
    if (g.count <= 0) {
        say("You don't have any " + g.name + " left.")
        return 2
    }
    g.count--
    if (g.id == enc.weakness) {
        enc.weaknessKnown = true
        gearBonus += 3
        raiseAlert(-25)
        drawEncounter()
        say("The " + g.name + " works! The " + enc.name + " is distracted. +3 to your next roll.")
    } else {
        raiseAlert(10)
        drawEncounter()
        say("The " + enc.name + " ignores the " + g.name + ".")
    }
    return 0
}

function triggerAbility() {
    if (enc.abilityKind == ABILITY_RETREAT) distance = Math.min(3, distance + 1)
    else if (enc.abilityKind == ABILITY_FEAR) penalty += 2
    else if (enc.abilityKind == ABILITY_GUST) distance = 3
    raiseAlert(5)
    drawEncounter()
    say(enc.abilityName.toUpperCase() + "! " + enc.abilityText)
}

// The cryptid's turn. Returns true if it escaped.
function cryptidTurn(): boolean {
    raiseAlert(randint(3, 7))
    if (Math.percentChance(20)) triggerAbility()
    drawEncounter()
    if (alertLevel >= 100) {
        say("The " + enc.name + " bolts! In a blink, it's gone.")
        return true
    }
    return false
}

function finishTurn(result: number) {
    let over = result == 1
    if (result == 0 && !over) over = cryptidTurn()
    if (over) {
        enc = null
        resumeExplore()
    } else {
        state = ST_ENCOUNTER
        drawEncounter()
    }
}

function chooseAction() {
    const a = ACTIONS[menuIndex]
    if (a == "GEAR") {
        state = ST_GEAR
        gearIndex = 0
        drawEncounter()
        return
    }
    state = ST_BUSY
    let result = 0
    if (a == "PHOTO") result = actPhoto()
    else if (a == "TRAP") result = actTrap()
    else if (a == "HUNT") result = actHunt()
    else if (a == "SNEAK") result = actSneak()
    else {
        say("You back away slowly and let it be.")
        result = 1
    }
    finishTurn(result)
}

// ---------------------------------------------------------------- journal
let journalIndex = 0

function statusText(c: Cryptid): string {
    if (!c.seen) return "not found"
    if (c.trapped + c.hunted > 0) return "caught x" + (c.trapped + c.hunted)
    if (c.photographed) return "photographed"
    return "spotted"
}

function drawJournal() {
    const img = overlay.image
    img.fill(13)
    img.drawRect(2, 2, 156, 116, 14)
    img.print("FIELD JOURNAL", 6, 6, 14, image.font8)
    let found = 0
    for (const c of cryptids) if (c.seen) found++
    img.print("Found " + found + "/" + cryptids.length + "  Pts " + info.score() + "  Clout " + clout, 6, 18, 12, image.font5)
    for (let i = 0; i < cryptids.length; i++) {
        const c = cryptids[i]
        const y = 28 + i * 22
        const sel = i == journalIndex
        if (sel) img.fillRect(5, y, 150, 20, 1)
        img.drawTransparentImage(c.seen ? c.icon : c.iconSilhouette, 8, y + 2)
        img.print(c.seen ? c.name : "???", 30, y + 2, 15, image.font8)
        img.print(statusText(c), 30, y + 12, 12, image.font5)
    }
    img.print("A: read entry   B: close", 6, 110, 12, image.font5)
}

function openJournal() {
    state = ST_JOURNAL
    freezePlayer()
    journalIndex = 0
    drawJournal()
    showOverlay()
}

function readEntry(c: Cryptid) {
    if (!c.seen) {
        say("??? - You haven't found this cryptid yet. Keep looking for tracks.")
        return
    }
    let t = c.name.toUpperCase() + "\n\"" + c.epithet + "\"\n" + c.rarity + " - " + c.region + "\nHabitat: " + c.habitatName
    if (c.photographed) {
        t += "\n \n" + c.notes
        t += "\n \nABILITY - " + c.abilityName + ": " + c.abilityText
        t += "\n \nSPOT " + c.spot + "+  PHOTO " + c.photo + "+\nTRAP " + c.trap + "+  HUNT " + c.hunt + "+"
        t += "\nTrap " + c.trapReward + " pts, Hunt " + c.huntReward + " pts"
        let weak = "???"
        if (c.weaknessKnown) {
            for (const g of gear) if (g.id == c.weakness) weak = g.name
        }
        t += "\nWeakness: " + weak
    } else {
        t += "\n \nTake a clear PHOTO to unlock the full entry."
    }
    t += "\n \nPhotos " + c.photos + "  Trapped " + c.trapped + "  Hunted " + c.hunted
    game.showLongText(t, DialogLayout.Full)
}

// ---------------------------------------------------------------- controls
function moveCursor(dx: number, dy: number) {
    if (state == ST_ENCOUNTER) {
        let col = menuIndex % 3
        let row = Math.idiv(menuIndex, 3)
        col = (col + dx + 3) % 3
        row = (row + dy + 2) % 2
        menuIndex = row * 3 + col
        drawEncounter()
    } else if (state == ST_GEAR) {
        gearIndex = (gearIndex + dy + gear.length) % gear.length
        drawEncounter()
    } else if (state == ST_JOURNAL) {
        journalIndex = (journalIndex + dy + cryptids.length) % cryptids.length
        drawJournal()
    }
}

controller.up.onEvent(ControllerButtonEvent.Pressed, function () { moveCursor(0, -1) })
controller.down.onEvent(ControllerButtonEvent.Pressed, function () { moveCursor(0, 1) })
controller.left.onEvent(ControllerButtonEvent.Pressed, function () { moveCursor(-1, 0) })
controller.right.onEvent(ControllerButtonEvent.Pressed, function () { moveCursor(1, 0) })

controller.A.onEvent(ControllerButtonEvent.Pressed, function () {
    if (state == ST_ENCOUNTER) {
        chooseAction()
    } else if (state == ST_GEAR) {
        state = ST_BUSY
        finishTurn(useGear(gear[gearIndex]))
    } else if (state == ST_JOURNAL) {
        state = ST_BUSY
        readEntry(cryptids[journalIndex])
        drawJournal()
        state = ST_JOURNAL
    }
})

controller.B.onEvent(ControllerButtonEvent.Pressed, function () {
    if (state == ST_EXPLORE) {
        openJournal()
    } else if (state == ST_JOURNAL) {
        resumeExplore()
    } else if (state == ST_GEAR) {
        state = ST_ENCOUNTER
        drawEncounter()
    }
})

// ---------------------------------------------------------------- start
hideOverlay()
game.showLongText("CRYPTID HUNTERS\n \nThe forests of the Pacific Northwest hide things nobody can explain. Find them, photograph them, trap them.\n \nArrows: move\nA: choose\nB: Field Journal\n \nWalk through deep forest, brush and rocky ridges to look for tracks.", DialogLayout.Full)
resumeExplore()
