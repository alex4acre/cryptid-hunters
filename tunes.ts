// Background music: a tiny step sequencer.
//
// A song is a few voices that play together. Each voice is a row of steps
// separated by spaces:
//   "A4"  start a note (letter, optional # or b, octave)
//   "-"   hold the previous note one more step
//   "."   rest
// All voices of a song must have the same number of steps.

class Voice {
    wave: WaveShape
    volume: number          // 0-255
    slide: number           // end pitch as a fraction of the start (1 = steady)
    freqs: number[]         // 0 = no new note on this step
    lengths: number[]       // in steps

    constructor(wave: WaveShape, volume: number, slide: number, notes: string) {
        this.wave = wave
        this.volume = volume
        this.slide = slide
        this.freqs = []
        this.lengths = []
        let last = -1
        for (const tok of notes.split(" ")) {
            if (tok == "") continue
            if (tok == "-") {
                this.freqs.push(0)
                this.lengths.push(0)
                if (last >= 0) this.lengths[last]++
            } else if (tok == ".") {
                this.freqs.push(0)
                this.lengths.push(0)
                last = -1
            } else {
                last = this.freqs.length
                this.freqs.push(Tunes.noteFreq(tok))
                this.lengths.push(1)
            }
        }
    }
}

class Song {
    stepMs: number
    loop: boolean
    voices: Voice[]
    steps: number

    constructor(stepMs: number, loop: boolean, voices: Voice[]) {
        this.stepMs = stepMs
        this.loop = loop
        this.voices = voices
        this.steps = 0
        for (const v of voices) this.steps = Math.max(this.steps, v.freqs.length)
    }
}

namespace Tunes {
    const SEMITONES = [9, 11, 0, 2, 4, 5, 7]   // A B C D E F G

    export function noteFreq(note: string): number {
        let semi = SEMITONES[note.charCodeAt(0) - 65]
        let i = 1
        if (note.charAt(1) == "#") { semi++; i++ }
        else if (note.charAt(1) == "b") { semi--; i++ }
        const octave = parseInt(note.substr(i))
        const midi = (octave + 1) * 12 + semi
        return 440 * Math.pow(2, (midi - 69) / 12)
    }

    let current: Song = null
    let pos = 0

    // Starts a song from the beginning, unless it is already playing.
    export function play(s: Song) {
        if (current == s) return
        current = s
        pos = 0
    }

    export function stop() {
        current = null
    }

    function playStep(s: Song, step: number) {
        for (const v of s.voices) {
            const f = v.freqs[step]
            if (!f) continue
            const ms = Math.max(30, v.lengths[step] * s.stepMs - 15)
            music.play(music.createSoundEffect(v.wave, f, Math.max(20, f * v.slide), v.volume, 0, ms,
                SoundExpressionEffect.None, InterpolationCurve.Linear), music.PlaybackMode.InBackground)
        }
    }

    control.runInParallel(function () {
        while (true) {
            const s = current
            if (!s) {
                pause(40)
                continue
            }
            if (pos >= s.steps) {
                pos = 0
                if (!s.loop) {
                    if (current == s) current = null
                    continue
                }
            }
            playStep(s, pos)
            pos++
            pause(s.stepMs)
        }
    })

    // ------------------------------------------------------------ songs

    // Exploring: a slow, mysterious walk through the woods (A minor).
    export const EXPLORE = new Song(260, true, [
        new Voice(WaveShape.Triangle, 70, 1,
            "A4 - - C5 E5 - D5 C5   A4 - - - . . F4 G4   G4 - - E4 G4 - C5 -   B4 - - - . . . . " +
            "A4 - - C5 E5 - A5 G5   F5 - E5 - C5 - A4 -   D5 - C5 - A4 - F4 A4   G#4 - - - E4 - - . "),
        new Voice(WaveShape.Sine, 110, 1,
            "A2 - - - E3 - - -   F2 - - - C3 - - -   C3 - - - G2 - - -   G2 - - - D3 - - - " +
            "A2 - - - E3 - - -   F2 - - - C3 - - -   D3 - - - A2 - - -   E2 - - - B2 - G#2 - ")
    ])

    // Exploring the Southern Swamp: a lazy, swung blues in E.
    export const SWAMP = new Song(150, true, [
        new Voice(WaveShape.Triangle, 70, 1,
            "B4 - - . . . G4 - A4 B4 - .   D5 - B4 A4 - G4 E4 - - . . .   " +
            "A4 - - C5 - C#5 E5 - C#5 A4 - .   G4 - E4 . . . . . . E4 - G4   " +
            "F#4 - A4 B4 - D#5 F#5 - - D#5 - B4   C#5 - - A4 - - E4 - G4 A4 - .   " +
            "B4 - G4 A4 - G4 E4 - - - - .   . . . . . . D#4 - F#4 A4 - B4"),
        new Voice(WaveShape.Sine, 110, 1,
            "E2 - G#2 B2 - C#3 E3 - C#3 B2 - G#2   E2 - G#2 B2 - C#3 E3 - C#3 B2 - G#2   " +
            "A2 - C#3 E3 - F#3 A3 - F#3 E3 - C#3   E2 - G#2 B2 - C#3 E3 - C#3 B2 - G#2   " +
            "B2 - D#3 F#3 - G#3 B3 - G#3 F#3 - D#3   A2 - C#3 E3 - F#3 A3 - F#3 E3 - C#3   " +
            "E2 - G#2 B2 - C#3 E3 - C#3 B2 - G#2   B2 - D#3 F#3 - G#3 B3 - G#3 F#3 - D#3")
    ])

    // An encounter: a heartbeat and a creeping bass line.
    export const ENCOUNTER = new Song(150, true, [
        new Voice(WaveShape.Triangle, 55, 1,
            ". . . . B4 - - -   C5 - B4 - . . . .   . . . . E5 - - -   F5 - E5 - D#5 - - - " +
            ". . . . B4 - - -   C5 - B4 - . . G4 -   F#4 - - - . . . .   . . . . . . . . "),
        new Voice(WaveShape.Sawtooth, 45, 1,
            "E2 . E2 . E2 . E2 F2   E2 . E2 . G2 . F2 .   E2 . E2 . E2 . E2 F2   C2 . C2 . B1 . B1 . " +
            "E2 . E2 . E2 . E2 F2   E2 . E2 . G2 . F2 .   E2 . E2 . E2 . E2 F2   C2 . C2 . B1 . B1 . "),
        new Voice(WaveShape.Sine, 200, 0.4,
            "A2 . A2 . . . . .   A2 . A2 . . . . .   A2 . A2 . . . . .   A2 . A2 . . . . . " +
            "A2 . A2 . . . . .   A2 . A2 . . . . .   A2 . A2 . . . . .   A2 . A2 . . . . . ")
    ])

    // A capture! Plays once (C major).
    export const FANFARE = new Song(110, false, [
        new Voice(WaveShape.Square, 50, 1,
            "G4 . C5 . E5 . G5 - - - E5 - G5 - - -   A5 - - - G5 - - - C6 - - - - - - - . ."),
        new Voice(WaveShape.Triangle, 70, 1,
            "E4 . G4 . C5 . E5 - - - C5 - E5 - - -   F5 - - - D5 - - - E5 - - - - - - - . ."),
        new Voice(WaveShape.Sine, 120, 1,
            "C3 - - - - - - - C3 - - - - - - -   F3 - - - G3 - - - C3 - - - - - - - . .")
    ])
}
