// Cryptid and gear data.
//
// PLACEHOLDER STATS: the numbers, abilities, weaknesses and notes below are
// stand-ins until the real cryptid CSV (cryptids_master_v11_photo_clout_2.csv)
// is added. Names and scroll epithets come from scroll_epithets_v1.csv.
// Rarity targets follow the one known example: Rare = Spot 5 / Photo 7 /
// Trap 6 / Hunt 8, rewards Trap 8 / Hunt 12.

// What happens when a cryptid's special ability goes off in an encounter.
const ABILITY_RETREAT = 0   // backs away: you end up farther from it
const ABILITY_FEAR = 1      // scares you: your next try is harder (shaky hands)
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
    headline: string        // newspaper word before its name: "ELUSIVE"
    place: string           // where the newspaper says it was caught
    art: Image
    silhouette: Image
    icon: Image             // 16x16 picture for the Field Journal list
    iconSilhouette: Image

    // Field Journal progress
    seen: boolean
    rumor: string           // what a witness told you, "" if nothing yet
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
        this.rumor = ""
        this.photographed = false
        this.weaknessKnown = false
        this.photos = 0
        this.trapped = 0
        this.hunted = 0
    }

    // A cryptid that has been trapped or hunted is gone for good.
    caught(): boolean {
        return this.trapped + this.hunted > 0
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

// A person on the map who has seen something.
class Witness {
    name: string
    art: Image
    col: number
    row: number
    cryptidId: string       // which cryptid their rumor is about ("" = none)
    rumor: string           // what they say the first time
    note: string            // what goes in the Field Journal
    quest: string           // what they ask for
    rewardGear: string      // gear id they give for a photo ("" = none)
    thanks: string
    idle: string            // what they say after that
    shortName: string       // for newspaper quotes
    pressQuote: string      // what they tell the newspaper after a capture
    talked: boolean
    rewarded: boolean
    sprite: Sprite

    constructor(name: string, art: Image, col: number, row: number) {
        this.name = name
        this.art = art
        this.col = col
        this.row = row
        this.cryptidId = ""
        this.rewardGear = ""
        this.quest = ""
        this.thanks = ""
        this.note = ""
        this.shortName = name
        this.pressQuote = ""
        this.talked = false
        this.rewarded = false
    }
}

namespace Data {
    export function witnesses(): Witness[] {
        const camper = new Witness("DALE the camper", Art.CAMPER, 22, 12)
        camper.cryptidId = "CR001"
        camper.rumor = "I saw something really odd last night. Looked like a bear, but way bigger... and it was walking on two legs! Out in the deep woods to the west."
        camper.note = "Dale saw a huge two-legged 'bear' in the deep woods to the west."
        camper.quest = "Get me a photo of it and I'll give you my spare Food Lure. It ate all my trail mix, I swear."
        camper.rewardGear = "lure"
        camper.thanks = "That's it! That's the thing! Here, take my Food Lure. Big hungry things can't resist it."
        camper.idle = "I'm not sleeping out here tonight. No way."
        camper.shortName = "Dale"
        camper.pressQuote = "I TOLD everyone it was real!"

        const fisher = new Witness("OLD PETE the fisherman", Art.FISHERMAN, 25, 16)
        fisher.cryptidId = "CR011"
        fisher.rumor = "A huge shadow passed right over my boat. Wings like a small airplane! It came down off the rocky ridge up north."
        fisher.note = "Pete saw a giant winged shadow coming off the rocky ridge to the north."
        fisher.quest = "Show me a photo and you can have my Signal Mirror. Big birds hate the glare."
        fisher.rewardGear = "mirror"
        fisher.thanks = "Well I'll be... a real Thunderbird! Here's that Signal Mirror. Flash it at the sky."
        fisher.idle = "Fish aren't biting. Everything in this lake is hiding from something."
        fisher.shortName = "Old Pete"
        fisher.pressQuote = "Biggest catch this lake ever saw!"

        const kid = new Witness("MAYA", Art.KID, 23, 24)
        kid.cryptidId = "CR009"
        kid.rumor = "There's a dog in the tall brush that stands up like a person! Its eyes glow red. Mom says I'm making it up."
        kid.note = "Maya saw a dog standing like a person in the tall brush. Red glowing eyes."
        kid.quest = "If you see it, take a picture so Mom believes me! I'll give you a Flare. Dad says bright light scares animals."
        kid.rewardGear = "flare"
        kid.thanks = "I KNEW it! I'm showing Mom right now! Here, take the Flare like I promised."
        kid.idle = "I'm staying on the path from now on."
        kid.shortName = "Maya"
        kid.pressQuote = "I KNEW it! Mom owes me an apology"

        const ranger = new Witness("RANGER KIM", Art.RANGER, 21, 24)
        ranger.rumor = "Strange reports all over the park lately. Talk to the visitors. They've seen more than they let on."
        ranger.idle = "Get close before you snap a photo. And if you learn what a creature hates, use it!"

        return [camper, fisher, kid, ranger]
    }


    export function cryptids(): Cryptid[] {
        const bigfoot = new Cryptid("CR001", "Bigfoot", "Wild Man of the Woods", Art.BIGFOOT, Art.BIGFOOT_ICON)
        bigfoot.setStats("Rare", 5, 7, 6, 8, 8, 12)
        bigfoot.region = "Pacific Northwest"
        bigfoot.habitat = Tiles.FOREST
        bigfoot.habitatName = "Deep forest"
        bigfoot.abilityName = "Vanishing Act"
        bigfoot.abilityText = "It slips between the trees, farther away."
        bigfoot.abilityKind = ABILITY_RETREAT
        bigfoot.weakness = "lure"
        bigfoot.notes = "A huge, shy forest giant. Leaves enormous bare footprints and is gone before you can raise a camera."
        bigfoot.clue = "Huge bare footprints, deep in the mud. Something heavy walked here..."
        bigfoot.headline = "LEGENDARY"
        bigfoot.place = "deep woods"

        const dogman = new Cryptid("CR009", "Dogman", "Stalker on Two Legs", Art.DOGMAN, Art.DOGMAN_ICON)
        dogman.setStats("Uncommon", 4, 5, 5, 7, 6, 9)
        dogman.region = "Northern woods"
        dogman.habitat = Tiles.BRUSH
        dogman.habitatName = "Brush and forest edge"
        dogman.abilityName = "Bone-Chilling Howl"
        dogman.abilityText = "Your hands shake. Your next try is harder."
        dogman.abilityKind = ABILITY_FEAR
        dogman.weakness = "flare"
        dogman.notes = "An upright, wolf-like creature with glowing eyes. Hates bright light."
        dogman.clue = "Deep claw marks on a stump, as high as your head..."
        dogman.headline = "ELUSIVE"
        dogman.place = "tall brush"

        const thunderbird = new Cryptid("CR011", "Thunderbird", "Terror from Above", Art.THUNDERBIRD, Art.THUNDERBIRD_ICON)
        thunderbird.setStats("Rare", 5, 7, 6, 8, 8, 12)
        thunderbird.region = "Western mountains"
        thunderbird.habitat = Tiles.RIDGE
        thunderbird.habitatName = "Rocky ridges"
        thunderbird.abilityName = "Wing Gust"
        thunderbird.abilityText = "Its giant wings blast you all the way back."
        thunderbird.abilityKind = ABILITY_GUST
        thunderbird.weakness = "mirror"
        thunderbird.notes = "A giant bird soaring over remote land. Its wingbeats sound like rolling thunder."
        thunderbird.clue = "A feather as long as your arm, caught on the rocks..."
        thunderbird.headline = "GIANT"
        thunderbird.place = "rocky ridges"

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
