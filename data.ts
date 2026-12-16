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

// One place you can travel to: its map, people, cryptids and gear.
class Region {
    name: string            // "Pacific Northwest"
    shortName: string       // for the Field Journal title
    paper: string           // the local newspaper
    station: string         // where you restock: "RANGER STATION"
    map: () => tiles.TileMapData
    background: number
    startCol: number
    startRow: number
    cryptids: Cryptid[]
    witnesses: Witness[]
    gear: string[]          // ids of the gear in your pack here (3 at most)
    intro: string
    finale: string          // said when its last cryptid is caught
    song: Song

    constructor(name: string, shortName: string) {
        this.name = name
        this.shortName = shortName
        this.startCol = 19
        this.startRow = 25
    }
}

namespace Data {
    export function regions(): Region[] {
        const pnw = new Region("Pacific Northwest", "PNW")
        pnw.paper = "THE TIMBERLINE GAZETTE"
        pnw.station = "RANGER STATION"
        pnw.map = Maps.pnwForest
        pnw.background = 6
        pnw.cryptids = cryptids()
        pnw.witnesses = witnesses()
        pnw.gear = ["lure", "flare", "mirror"]
        pnw.song = Tunes.EXPLORE
        pnw.intro = "CRYPTID HUNTERS\n \nThe forests of the Pacific Northwest hide things nobody can explain. Find them, photograph them, trap them.\n \nArrows: move\nA: talk / choose\nB: Field Journal\n \nTalk to people with a ! to hear rumors, then look for tracks in the deep forest, brush and rocky ridges."
        pnw.finale = "That's every cryptid in the Pacific Northwest! Ranger Kim got a call: something strange is stinking up the swamps down south. Head to the ranger station when you're ready to travel."

        const swamp = new Region("Southern Swamp", "SWAMP")
        swamp.paper = "THE BAYOU BUGLE"
        swamp.station = "BAIT SHOP"
        swamp.map = Maps.southernSwamp
        swamp.background = 6
        swamp.cryptids = swampCryptids()
        swamp.witnesses = swampWitnesses()
        swamp.gear = ["lure", "flare", "beans"]
        swamp.song = Tunes.SWAMP
        swamp.intro = "SOUTHERN SWAMP\n \nYou step off the bus into the heat: cypress trees, black water and a million buzzing bugs. Folks here whisper about a stinking ape, a werewolf of the bayou and a lizard man.\n \nTalk to the locals, then look for tracks in the cypress swamp, the bayou shallows and the marsh. The bait shop restocks your gear."
        swamp.finale = "You caught every cryptid in the swamp too! Two regions, six cryptids. You're a legend. More places to explore are coming soon..."

        return [pnw, swamp]
    }

    export function swampWitnesses(): Witness[] {
        const guide = new Witness("GATOR GUS the airboat guide", Art.GUIDE, 21, 9)
        guide.cryptidId = "SW01"
        guide.rumor = "Smelled it before I saw it. Rotten eggs and wet dog! Seven feet tall, red fur, standing in the cypress swamp out west."
        guide.note = "Gus smelled a terrible stink and saw a red-furred ape in the cypress swamp to the west."
        guide.quest = "Get me a photo and I'll give you a Food Lure. It went straight for my bait bucket."
        guide.rewardGear = "lure"
        guide.thanks = "Ha! That's the stinker! Here's a Food Lure. Hold your nose."
        guide.idle = "Smell that? ...Nope, just the swamp."
        guide.shortName = "Gus"
        guide.pressQuote = "I smelled it from my airboat!"

        const teller = new Witness("MAMA JO the storyteller", Art.STORYTELLER, 22, 24)
        teller.cryptidId = "SW02"
        teller.rumor = "My grandmother told me about the rougarou: a wolf's head on a man's body, prowling the bayou up north. Folks heard howling out there just last week."
        teller.note = "Mama Jo says the rougarou prowls the bayou shallows to the north. A wolf's head on a man's body."
        teller.quest = "Show me a photo and I'll give you my Counting Beans. A rougarou can't help counting every one."
        teller.rewardGear = "beans"
        teller.thanks = "Lord have mercy, it's real! Take these Counting Beans, child."
        teller.idle = "Keep a few beans in your pocket. Just in case."
        teller.shortName = "Mama Jo"
        teller.pressQuote = "Grandma was right!"

        const teen = new Witness("TYLER", Art.TEEN, 32, 24)
        teen.cryptidId = "SW03"
        teen.rumor = "Something clawed up my truck last night! Green, scaly, with red eyes. It ran off into the marsh to the east."
        teen.note = "Tyler saw a green, scaly creature with red eyes run into the marsh to the east."
        teen.quest = "Take a picture so the insurance guy believes me! I'll give you a Flare."
        teen.rewardGear = "flare"
        teen.thanks = "YES! Proof! Here's the Flare. It really hated my headlights."
        teen.idle = "I'm parking in the garage from now on."
        teen.shortName = "Tyler"
        teen.pressQuote = "Who's paying for my truck?"

        const warden = new Witness("WARDEN RUIZ", Art.WARDEN, 16, 24)
        warden.rumor = "Welcome to the swamp. Stick to the boardwalks when you can, and talk to the locals. Everybody here has a story."
        warden.idle = "Out here a Food Lure, a Flare and a bag of beans can save your hide."

        return [guide, teller, teen, warden]
    }

    export function swampCryptids(): Cryptid[] {
        const ape = new Cryptid("SW01", "Skunk Ape", "Stink of the Swamp", Art.SKUNK_APE, Art.SKUNK_APE_ICON)
        ape.setStats("Uncommon", 4, 5, 5, 7, 6, 9)
        ape.region = "Southern swamps"
        ape.habitat = Tiles.SWAMP
        ape.habitatName = "Cypress swamp"
        ape.abilityName = "Stench Cloud"
        ape.abilityText = "The smell makes your eyes water. Your next try is harder."
        ape.abilityKind = ABILITY_FEAR
        ape.weakness = "lure"
        ape.notes = "Bigfoot's smelly southern cousin. Reddish fur matted with moss. You can smell it from a long way off."
        ape.clue = "A rotten-egg stink hangs in the air. Big muddy handprints on a cypress..."
        ape.headline = "SMELLY"
        ape.place = "cypress swamp"

        const rougarou = new Cryptid("SW02", "Rougarou", "Werewolf of the Bayou", Art.ROUGAROU, Art.ROUGAROU_ICON)
        rougarou.setStats("Rare", 6, 7, 7, 8, 9, 13)
        rougarou.region = "Louisiana bayous"
        rougarou.habitat = Tiles.BAYOU
        rougarou.habitatName = "Bayou shallows"
        rougarou.abilityName = "Into the Mist"
        rougarou.abilityText = "It drops to all fours and slinks deeper into the bayou."
        rougarou.abilityKind = ABILITY_RETREAT
        rougarou.weakness = "beans"
        rougarou.notes = "A wolf-headed man from old Cajun stories. Legend says it must stop and count anything spilled in front of it."
        rougarou.clue = "Wolf tracks in the mud... that turn into bare human footprints halfway along."
        rougarou.headline = "HOWLING"
        rougarou.place = "bayou"

        const lizard = new Cryptid("SW03", "Lizard Man", "Scaly Terror of the Marsh", Art.LIZARD_MAN, Art.LIZARD_MAN_ICON)
        lizard.setStats("Uncommon", 5, 6, 5, 7, 7, 10)
        lizard.region = "South Carolina marsh"
        lizard.habitat = Tiles.MARSH
        lizard.habitatName = "Marsh reeds"
        lizard.abilityName = "Swamp Charge"
        lizard.abilityText = "It charges at you and you scramble all the way back!"
        lizard.abilityKind = ABILITY_GUST
        lizard.weakness = "flare"
        lizard.notes = "A seven-foot, green, scaly man with red eyes and three fingers on each hand. Hates bright lights."
        lizard.clue = "Three-toed tracks in the mud, and deep scratches on an old fence post..."
        lizard.headline = "SCALY"
        lizard.place = "marsh"

        return [ape, rougarou, lizard]
    }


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
            new Gear("mirror", "Signal Mirror", 2, "Flashes sunlight skyward."),
            new Gear("beans", "Counting Beans", 2, "It has to count them all.")
        ]
    }

    // Ordinary animals: sometimes a trail is just wildlife.
    export function wildlifeFor(habitat: Image): string {
        if (habitat == Tiles.RIDGE) return "mountain goat"
        if (habitat == Tiles.FOREST) return "black bear"
        if (habitat == Tiles.SWAMP) return "raccoon"
        if (habitat == Tiles.BAYOU) return "alligator"
        if (habitat == Tiles.MARSH) return "great blue heron"
        return "deer"
    }
}
