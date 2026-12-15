// Skill minigames used instead of dice rolls. Each returns true on success.
//
// `target` is the card's number for that action (higher = harder, about 3-9).
// `bonus` makes it easier (being close, the right gear, following a trail)
// and can be negative (a cryptid's ability shook you).

namespace Minigames {
    const FRAME_MS = 20

    // 0 = trivial ... 10 = brutal
    export function difficulty(target: number, bonus: number): number {
        return Math.max(0, Math.min(10, target - bonus))
    }

    export function difficultyName(target: number, bonus: number): string {
        const d = difficulty(target, bonus)
        if (d <= 3) return "Easy"
        if (d <= 5) return "Medium"
        if (d <= 7) return "Hard"
        return "Very hard"
    }

    // The button that started the minigame is usually still held down.
    function waitForRelease() {
        pauseUntil(() => !controller.A.isPressed())
    }

    function panel(img: Image, title: string, hint: string) {
        img.fillRect(0, 80, 160, 40, 12)
        img.drawRect(0, 80, 160, 40, 1)
        img.print(title, 5, 83, 5, image.font8)
        img.print(hint, 5, 112, 1, image.font5)
    }

    function timeBar(img: Image, left: number, total: number) {
        const w = Math.max(0, Math.idiv(left * 150, total))
        img.fillRect(5, 108, 150, 2, 15)
        img.fillRect(5, 108, w, 2, left * 4 < total ? 2 : 9)
    }

    function result(img: Image, ok: boolean, text: string) {
        img.fillRect(30, 40, 100, 22, ok ? 7 : 2)
        img.drawRect(30, 40, 100, 22, 15)
        const f = image.font8
        img.print(text, 80 - Math.idiv(text.length * f.charWidth, 2), 47, 1, f)
        if (ok) music.play(music.melodyPlayable(music.baDing), music.PlaybackMode.InBackground)
        else music.play(music.melodyPlayable(music.thump), music.PlaybackMode.InBackground)
        pause(900)
        drawEncounter()     // clear the banner (does nothing outside an encounter)
        settleInput()
    }

    // ------------------------------------------------------------ timing bar
    // A marker sweeps back and forth; press A while it is in the green zone.
    // Used for TRAP (1 hit) and HUNT (2 hits).
    export function timing(title: string, target: number, bonus: number, hits: number): boolean {
        const img = overlay.image
        const d = difficulty(target, bonus)
        const zoneW = Math.max(6, 34 - d * 3)
        const speed = 1.2 + d * 0.2
        const limit = 300
        drawEncounter()
        waitForRelease()
        for (let h = 0; h < hits; h++) {
            const zoneX = randint(20, 150 - zoneW)
            let x = 10
            let dir = 1
            let pressed = false
            let left = limit
            while (left > 0) {
                x += dir * speed
                if (x >= 150) { x = 150; dir = -1 }
                if (x <= 10) { x = 10; dir = 1 }
                panel(img, title + (hits > 1 ? "  " + (h + 1) + "/" + hits : ""), "Press A in the green!")
                img.fillRect(10, 95, 141, 9, 15)
                img.fillRect(zoneX, 95, zoneW, 9, 7)
                img.fillRect(Math.round(x) - 1, 92, 3, 15, 5)
                timeBar(img, left, limit)
                if (controller.A.isPressed()) { pressed = true; break }
                pause(FRAME_MS)
                left--
            }
            const ok = pressed && x >= zoneX - 1 && x <= zoneX + zoneW + 1
            if (!ok) {
                result(img, false, pressed ? "MISSED!" : "TOO SLOW!")
                return false
            }
            if (h < hits - 1) {
                result(img, true, "HIT! AGAIN!")
                drawEncounter()
            }
            waitForRelease()
        }
        result(img, true, "PERFECT!")
        return true
    }

    // ------------------------------------------------------------ viewfinder
    // The cryptid moves around; keep it in the centre of the frame and press A.
    export function photo(c: Cryptid, target: number, bonus: number, shaky: boolean): boolean {
        const img = overlay.image
        const d = difficulty(target, bonus)
        const speed = 0.3 + d * 0.08
        const radius = Math.max(4, 15 - d)
        const limit = 300
        let cx = randint(50, 110)
        let cy = 50
        let vx = Math.percentChance(50) ? speed : -speed
        let vy = (Math.percentChance(50) ? speed : -speed) / 2
        let fx = cx < 80 ? 125 : 35
        let fy = 50
        waitForRelease()
        let left = limit
        while (left > 0) {
            // the cryptid wanders
            if (Math.percentChance(3)) vx = -vx
            if (Math.percentChance(3)) vy = -vy
            cx += vx
            cy += vy
            if (cx < 24 || cx > 136) { vx = -vx; cx = Math.max(24, Math.min(136, cx)) }
            if (cy < 38 || cy > 62) { vy = -vy; cy = Math.max(38, Math.min(62, cy)) }
            // the camera follows the arrow keys
            const camSpeed = 1.8
            if (controller.left.isPressed()) fx -= camSpeed
            if (controller.right.isPressed()) fx += camSpeed
            if (controller.up.isPressed()) fy -= camSpeed
            if (controller.down.isPressed()) fy += camSpeed
            if (shaky) {
                fx += randint(-1, 1)
                fy += randint(-1, 1)
            }
            fx = Math.max(16, Math.min(144, fx))
            fy = Math.max(30, Math.min(72, fy))

            drawSceneBackground(img, c.habitat)
            img.drawTransparentImage(c.art, Math.round(cx) - 16, Math.round(cy) - 16)
            drawAlertBar(img)
            // viewfinder
            const l = Math.round(fx) - 22
            const t = Math.round(fy) - 16
            for (const corner of [[l, t, 1, 1], [l + 44, t, -1, 1], [l, t + 32, 1, -1], [l + 44, t + 32, -1, -1]]) {
                img.drawLine(corner[0], corner[1], corner[0] + corner[2] * 7, corner[1], 1)
                img.drawLine(corner[0], corner[1], corner[0], corner[1] + corner[3] * 7, 1)
            }
            img.drawCircle(Math.round(fx), Math.round(fy), radius, 5)
            img.drawLine(Math.round(fx) - 2, Math.round(fy), Math.round(fx) + 2, Math.round(fy), 5)
            img.drawLine(Math.round(fx), Math.round(fy) - 2, Math.round(fx), Math.round(fy) + 2, 5)
            panel(img, "PHOTO", "Arrows: aim   A: snap!")
            img.print("Get it in the circle", 5, 96, 1, image.font5)
            timeBar(img, left, limit)

            if (controller.A.isPressed()) {
                img.fill(1)
                music.play(music.tonePlayable(1500, 40), music.PlaybackMode.InBackground)
                pause(80)
                const dx = cx - fx
                const dy = cy - fy
                const ok = dx * dx + dy * dy <= radius * radius
                drawEncounter()
                result(img, ok, ok ? "GREAT SHOT!" : "BLURRY!")
                return ok
            }
            pause(FRAME_MS)
            left--
        }
        drawEncounter()
        result(img, false, "IT GOT AWAY!")
        return false
    }

    // ------------------------------------------------------------ red light, green light
    // Hold RIGHT to creep closer; freeze while the cryptid is looking.
    export function sneak(c: Cryptid, target: number, bonus: number): boolean {
        const img = overlay.image
        const d = difficulty(target, bonus)
        const warnFrames = Math.max(8, 30 - d * 2)
        const limit = 500
        let progress = 0
        let phase = 0           // 0 turned away, 1 about to look, 2 looking
        let timer = randint(40, 80)
        waitForRelease()
        let left = limit
        while (left > 0) {
            timer--
            if (timer <= 0) {
                if (phase == 0) {
                    phase = 1
                    timer = warnFrames
                    music.play(music.tonePlayable(220, 60), music.PlaybackMode.InBackground)
                } else if (phase == 1) {
                    phase = 2
                    timer = randint(35, 60)
                } else {
                    phase = 0
                    timer = randint(30, Math.max(35, 90 - d * 5))
                }
            }
            const moving = controller.right.isPressed()
            if (moving && phase == 2) {
                drawEncounter()
                result(img, false, "IT SAW YOU!")
                return false
            }
            if (moving) progress += 1.4

            drawSceneBackground(img, c.habitat)
            const pic = phase == 2 ? c.art : c.silhouette
            if (distance == 1) img.drawTransparentImage(pic.doubled(), 48, 14)
            else img.drawTransparentImage(pic, 64, 36)
            if (phase == 1) img.print("?", 92, 24, 5, image.font8)
            if (phase == 2) img.print("!", 92, 24, 2, image.font8)
            drawAlertBar(img)
            panel(img, phase == 2 ? "FREEZE!" : "SNEAK", "Hold RIGHT. Freeze on ?")
            img.fillRect(10, 97, 141, 5, 15)
            img.fillRect(10, 97, Math.min(141, Math.round(progress * 1.41)), 5, 7)
            const px = Math.min(141, Math.round(progress * 1.41)) + 7
            img.fillRect(px, 91, 4, 4, 4)       // you: a little orange hunter
            img.fillRect(px, 89, 4, 2, 14)
            timeBar(img, left, limit)

            if (progress >= 100) {
                drawEncounter()
                result(img, true, "MADE IT!")
                return true
            }
            pause(FRAME_MS)
            left--
        }
        drawEncounter()
        result(img, false, "TOO SLOW!")
        return false
    }

    // ------------------------------------------------------------ search the bushes
    // Watch the bushes: something's eyes flash in one of them. Pick that bush.
    export function spot(habitat: Image, target: number, bonus: number): boolean {
        const img = overlay.image
        const d = difficulty(target, bonus)
        const n = target >= 5 ? 4 : 3
        const flashFrames = Math.max(5, 24 - d * 2)
        const correct = randint(0, n - 1)
        const gap = Math.idiv(160, n)
        let shake = -1
        let eyes = false

        function draw(cursor: number, title: string, hint: string) {
            drawSceneBackground(img, habitat)
            img.fillRect(0, 0, 160, 19, 15)     // title bar (no alert meter here)
            img.print("SPOT", 4, 6, 5, image.font8)
            for (let i = 0; i < n; i++) {
                const bx = i * gap + Math.idiv(gap, 2) + (i == shake ? randint(-2, 2) : 0)
                // dark outline first so the bush stands out on any background
                img.fillCircle(bx, 63, 17, 15)
                img.fillCircle(bx - 9, 70, 12, 15)
                img.fillCircle(bx + 9, 70, 12, 15)
                img.fillCircle(bx, 63, 16, 6)
                img.fillCircle(bx - 9, 70, 11, 6)
                img.fillCircle(bx + 9, 70, 11, 6)
                img.fillCircle(bx - 5, 56, 4, 7)
                img.fillCircle(bx + 7, 66, 3, 7)
                if (eyes && i == correct) {
                    img.fillRect(bx - 6, 59, 4, 3, 5)
                    img.fillRect(bx + 3, 59, 4, 3, 5)
                }
                if (i == cursor) img.print("v", bx - 3, 40, 1, image.font8)
            }
            panel(img, title, hint)
        }

        // watch phase: decoy rustles, and one quick glimpse of eyes
        const events: number[] = []
        for (let k = 0; k < 2 + Math.idiv(d, 3); k++) events.push(randint(0, n - 1))
        events.insertAt(randint(0, events.length), -1)   // -1 = the real glimpse
        draw(-1, "WATCH...", "Something is hiding here")
        pause(800)
        for (const e of events) {
            if (e == -1) {
                eyes = true
                shake = -1
                for (let f = 0; f < flashFrames; f++) { draw(-1, "WATCH...", "Something is hiding here"); pause(FRAME_MS) }
                eyes = false
            } else {
                shake = e
                music.play(music.tonePlayable(300, 30), music.PlaybackMode.InBackground)
                for (let f = 0; f < 15; f++) { draw(-1, "WATCH...", "Something is hiding here"); pause(FRAME_MS) }
                shake = -1
            }
            draw(-1, "WATCH...", "Something is hiding here")
            pause(randint(250, 500))
        }

        // choose phase
        let cursor = Math.idiv(n, 2)
        let wasL = false
        let wasR = false
        const limit = 300
        let left = limit
        waitForRelease()
        while (left > 0) {
            const l = controller.left.isPressed()
            const r = controller.right.isPressed()
            if (l && !wasL) cursor = Math.max(0, cursor - 1)
            if (r && !wasR) cursor = Math.min(n - 1, cursor + 1)
            wasL = l
            wasR = r
            draw(cursor, "WHERE IS IT?", "Left/Right, then A")
            timeBar(img, left, limit)
            if (controller.A.isPressed()) break
            pause(FRAME_MS)
            left--
        }
        const ok = left > 0 && cursor == correct
        eyes = true
        draw(cursor, ok ? "FOUND IT!" : "WRONG BUSH", "")
        result(img, ok, ok ? "SPOTTED!" : "MISSED IT!")
        return ok
    }
}
