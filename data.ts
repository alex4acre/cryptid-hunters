// Cryptid and gear data.
//
// PLACEHOLDER STATS: the numbers, abilities, weaknesses and notes below are
// stand-ins until the real cryptid CSV (cryptids_master_v11_photo_clout_2.csv)
// is added. Names and scroll epithets come from scroll_epithets_v1.csv.
// Rarity targets follow the one known example: Rare = Spot 5 / Photo 7 /
// Trap 6 / Hunt 8, rewards Trap 8 / Hunt 12.

// What happens when a cryptid's special ability goes off in an encounter.
const ABILITY_RETREAT = 0   // backs away: you end up farther from it
const ABILITY_FEAR = 1      // scares you: -2 on your next roll
const ABILITY_GUST = 2      // knocks you all the way back to FAR

class Cryptid {
    id: string
    name: string
    epithet: string
    rarity: string
    region: string
    habitat: Image          // the map tile it is found on
    habitatName: string
    spot: number
    photo: number
    trap: number
    hunt: number
    trapReward: number
    huntReward: number
    abilityName: string
    abilityText: string
    abilityKind: number
    weakness: string        // id of the gear item it is vulnerable to
    notes: string
    clue: string            // what you see when you find its tracks
    art: Image
    silhouette: Image
    icon: Image             // 16x16 picture for the Field Journal list
    iconSilhouette: Image

    // Field Journal progress
    seen: boolean
    photographed: boolean
    weaknessKnown: boolean
    photos: number
    trapped: number
    hunted: number

    constructor(id: string, name: string, epithet: string, art: Image, icon: Image) {
        this.id = id
        this.name = name
        this.epithet = epithet
        this.art = art
        this.silhouette = art.clone()
        this.icon = icon
        this.iconSilhouette = icon.clone()
        for (let c = 1; c < 15; c++) {
            this.silhouette.replace(c, 15)
            this.iconSilhouette.replace(c, 15)
        }
        this.seen = false
        this.photographed = false
        this.weaknessKnown = false
        this.photos = 0
        this.trapped = 0
        this.hunted = 0
    }

    setStats(rarity: string, spot: number, photo: number, trap: number, hunt: number, trapReward: number, huntReward: number) {
        this.rarity = rarity
        this.spot = spot
        this.photo = photo
        this.trap = trap
        this.hunt = hunt
        this.trapReward = trapReward
        this.huntReward = huntReward
    }
}

class Gear {
    id: string
    name: string
    count: number
    max: number
    desc: string
    constructor(id: string, name: string, max: number, desc: string) {
        this.id = id
        this.name = name
        this.max = max
        this.count = max
        this.desc = desc
    }
}

namespace Data {
    export function cryptids(): Cryptid[] {
        const bigfoot = new Cryptid("CR001", "Bigfoot", "Wild Man of the Woods", Art.BIGFOOT, Art.BIGFOOT_ICON)
        bigfoot.setStats("Rare", 5, 7, 6, 8, 8, 12)
        bigfoot.region = "Pacific Northwest"
        bigfoot.habitat = Tiles.FOREST
        bigfoot.habitatName = "Deep forest"
        bigfoot.abilityName = "Vanishing Act"
        bigfoot.abilityText = "Slips silently between the trees and puts distance between you."
        bigfoot.abilityKind = ABILITY_RETREAT
        bigfoot.weakness = "lure"
        bigfoot.notes = "A huge, shy forest giant. Leaves enormous bare footprints and is gone before you can raise a camera."
        bigfoot.clue = "Huge bare footprints, deep in the mud. Something heavy walked here..."

        const dogman = new Cryptid("CR009", "Dogman", "Stalker on Two Legs", Art.DOGMAN, Art.DOGMAN_ICON)
        dogman.setStats("Uncommon", 4, 5, 5, 7, 6, 9)
        dogman.region = "Northern woods"
        dogman.habitat = Tiles.BRUSH
        dogman.habitatName = "Brush and forest edge"
        dogman.abilityName = "Bone-Chilling Howl"
        dogman.abilityText = "A howl so eerie your hands shake. Your next roll gets -2."
        dogman.abilityKind = ABILITY_FEAR
        dogman.weakness = "flare"
        dogman.notes = "An upright, wolf-like creature with glowing eyes. Hates bright light."
        dogman.clue = "Deep claw marks on a stump, as high as your head..."

        const thunderbird = new Cryptid("CR011", "Thunderbird", "Terror from Above", Art.THUNDERBIRD, Art.THUNDERBIRD_ICON)
        thunderbird.setStats("Rare", 5, 7, 6, 8, 8, 12)
        thunderbird.region = "Western mountains"
        thunderbird.habitat = Tiles.RIDGE
        thunderbird.habitatName = "Rocky ridges"
        thunderbird.abilityName = "Wing Gust"
        thunderbird.abilityText = "One beat of its giant wings blasts you all the way back."
        thunderbird.abilityKind = ABILITY_GUST
        thunderbird.weakness = "mirror"
        thunderbird.notes = "A giant bird soaring over remote land. Its wingbeats sound like rolling thunder."
        thunderbird.clue = "A feather as long as your arm, caught on the rocks..."

        return [bigfoot, dogman, thunderbird]
    }

    export function gear(): Gear[] {
        return [
            new Gear("lure", "Food Lure", 2, "Big hungry things love it."),
            new Gear("flare", "Flare", 2, "A blinding burst of light."),
            new Gear("mirror", "Signal Mirror", 2, "Flashes sunlight skyward.")
        ]
    }

    // Ordinary animals: sometimes a trail is just wildlife.
    export function wildlifeFor(habitat: Image): string {
        if (habitat == Tiles.RIDGE) return "mountain goat"
        if (habitat == Tiles.FOREST) return "black bear"
        return "deer"
    }
}
