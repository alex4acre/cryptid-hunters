// The front page that spins onto the screen when you trap or hunt a cryptid.

namespace Newspaper {
    const W = 156
    const H = 116
    const PAPER = 1
    const INK = 15
    const GRAY = 11
    const COL_X = 60            // left edge of the article column
    const COL_CHARS = 15
    const LINE_H = 7

    let issue = 0

    function centered(img: Image, text: string, y: number, color: number, f: image.Font) {
        img.print(text, Math.idiv(W - text.length * f.charWidth, 2), y, color, f)
    }

    function rule(img: Image, y: number) {
        img.drawLine(3, y, W - 4, y, INK)
    }

    // Word-wraps text into lines of at most `width` characters.
    function wrap(text: string, width: number): string[] {
        const lines: string[] = []
        let line = ""
        for (const word of text.split(" ")) {
            if (word == "") continue
            if (line == "") line = word
            else if (line.length + 1 + word.length <= width) line += " " + word
            else {
                lines.push(line)
                line = word
            }
        }
        if (line != "") lines.push(line)
        return lines
    }

    // Turns a colour picture into a black-and-white newspaper photo.
    function newsprint(src: Image): Image {
        const img = src.clone()
        for (const c of [1, 3, 5, 9, 13]) img.replace(c, 1)
        for (const c of [2, 4, 6, 7, 8, 10, 11, 14]) img.replace(c, 12)
        return img
    }

    function drawPhoto(img: Image, c: Cryptid, hunted: boolean) {
        const x = 4
        const y = 56
        const w = 52
        const h = 46
        img.fillRect(x, y, w, h, 13)
        // a few trees and the ground
        for (let tx = x + 3; tx < x + w; tx += 13) img.fillRect(tx, y + 4, 4, h - 8, GRAY)
        img.fillRect(x, y + h - 7, w, 7, GRAY)
        const art = newsprint(c.art)
        if (hunted) {
            img.drawTransparentImage(art, x + 2, y + h - 36)
            img.drawTransparentImage(newsprint(Art.PLAYER), x + 34, y + h - 21)
        } else {
            img.drawTransparentImage(art, x + 10, y + h - 36)
            // the cage
            img.drawRect(x + 6, y + 6, 40, h - 10, INK)
            for (let bx = x + 12; bx < x + 46; bx += 6) img.drawLine(bx, y + 6, bx, y + h - 5, INK)
        }
        img.drawRect(x, y, w, h, INK)
    }

    function quoteFor(c: Cryptid, hunted: boolean): string {
        for (const w of witnesses) {
            if (w.cryptidId == c.id && w.talked && w.pressQuote != "") {
                return "\"" + w.pressQuote + "\" -" + w.shortName
            }
        }
        if (hunted) return "\"Nobody will believe this!\" -Ranger Kim"
        return "\"We need a bigger cage!\" -Ranger Kim"
    }

    function drawPage(c: Cryptid, hunted: boolean, points: number, cloutGain: number): Image {
        const img = image.create(W, H)
        img.fill(PAPER)
        img.drawRect(0, 0, W, H, INK)

        centered(img, region.paper, 3, INK, image.font8)
        rule(img, 12)
        rule(img, 14)
        img.print("EXTRA!", 4, 16, 2, image.font5)
        centered(img, "No. " + issue, 16, INK, image.font5)
        img.print("25 CENTS", W - 4 - 8 * 6, 16, INK, image.font5)
        rule(img, 23)

        centered(img, c.headline + " " + c.name.toUpperCase(), 26, INK, image.font8)
        const big = hunted ? "BAGGED!" : "CAPTURED!"
        const bigFont = image.doubledFont(image.font8)
        if (big.length * bigFont.charWidth <= W - 4) centered(img, big, 35, INK, bigFont)
        else centered(img, big, 39, INK, image.font8)
        rule(img, 53)

        drawPhoto(img, c, hunted)

        // the long story with the quote if it fits, else a short one with the quote
        const verb = hunted ? "brought down" : "trapped"
        const quote = wrap(quoteFor(c, hunted), COL_CHARS)
        const maxLines = 6
        let lines = wrap(c.epithet + " " + verb + " in the " + c.place + "!", COL_CHARS)
        if (lines.length + quote.length <= maxLines) lines = lines.concat(quote)
        else {
            const short = wrap(c.name + " " + verb + "!", COL_CHARS)
            if (short.length + quote.length <= maxLines) lines = short.concat(quote)
        }
        for (let i = 0; i < lines.length && i < maxLines; i++) {
            img.print(lines[i], COL_X, 56 + i * LINE_H, INK, image.font5)
        }
        // fake small print to fill the rest of the column
        for (let i = lines.length; i < maxLines; i++) {
            const y = 57 + i * LINE_H
            img.fillRect(COL_X, y, 88 - ((i * 23) % 30), 2, GRAY)
        }

        // the reward strip
        img.fillRect(1, H - 11, W - 2, 10, INK)
        let reward = "+" + points + " PTS"
        if (cloutGain > 0) reward += "  +" + cloutGain + " CLOUT"
        img.print(reward, 5, H - 9, 5, image.font5)
        img.print("A: OK", W - 5 - 5 * 6, H - 9, 1, image.font5)
        return img
    }

    // Spins the front page onto the screen and waits for A.
    export function show(c: Cryptid, hunted: boolean, points: number, cloutGain: number) {
        issue++
        const page = sprites.create(drawPage(c, hunted, points, cloutGain), SpriteKind.Overlay)
        page.setFlag(SpriteFlag.RelativeToCamera, true)
        page.setFlag(SpriteFlag.Ghost, true)
        page.z = 200
        page.setPosition(80, 60)

        Tunes.stop()
        music.play(music.createSoundEffect(WaveShape.Noise, 3000, 600, 90, 20, 700,
            SoundExpressionEffect.None, InterpolationCurve.Linear), music.PlaybackMode.InBackground)
        const frames = 24
        for (let i = 1; i <= frames; i++) {
            const t = i / frames
            page.scale = 0.05 + 0.95 * t
            page.rotationDegrees = (1 - t) * 720
            pause(30)
        }
        page.scale = 1
        page.rotationDegrees = 0
        music.play(music.createSoundEffect(WaveShape.Noise, 200, 50, 255, 0, 150,
            SoundExpressionEffect.None, InterpolationCurve.Linear), music.PlaybackMode.InBackground)
        Tunes.play(Tunes.FANFARE)

        pauseUntil(() => !controller.A.isPressed() && !controller.B.isPressed())
        pause(500)      // don't let a hurried press skip the page straight away
        pauseUntil(() => controller.A.isPressed())
        page.destroy()
        settleInput()
    }
}
