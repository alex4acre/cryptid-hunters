
> Open this page at [https://alex4acre.github.io/cryptid-hunters/](https://alex4acre.github.io/cryptid-hunters/)

# Cryptid Hunters

A top-down cryptid-hunting adventure for MakeCode Arcade. Explore the wilds,
follow tracks, and photograph, trap or hunt legendary creatures to fill your
Field Journal.

**Prototype:** two regions with three cryptids each:

- **Pacific Northwest:** Bigfoot, Dogman and Thunderbird
- **Southern Swamp:** Skunk Ape, Rougarou and Lizard Man

Catch every cryptid in the Pacific Northwest, then go to the ranger station
to travel to the Southern Swamp. Your points, Clout and gear come with you.

## Play it

1. Open https://arcade.makecode.com
2. Choose **Import**, then **Import URL**, and paste this repository's GitHub URL.
3. The game opens in the JavaScript editor and runs in the simulator.

## How to play

| Control | Exploring | Encounter |
|---|---|---|
| Arrows | Walk | Move the menu cursor / play the minigame |
| A | Talk to someone nearby | Choose an action |
| B | Open the Field Journal | Back out of the gear menu |

- **Witnesses:** people with a **!** over their head have seen something. Talk to
  them for a **rumor**: it goes in your Field Journal and makes that cryptid's
  tracks show up more often. Bring them a photo of it and they'll give you gear.
  - Dale the camper (by the lake) - Bigfoot
  - Old Pete the fisherman (end of the lake path) - Thunderbird
  - Maya (next to the ranger station) - Dogman
  - Ranger Kim (ranger station) - tips
- **Tracking:** walking through **deep forest** (Bigfoot), **brush** (Dogman) or
  **rocky ridges** (Thunderbird) can turn up tracks. Walk onto them to play
  **Spot**: watch the bushes, notice where eyes flash, then pick that bush. Miss,
  and the trail continues and gets easier, for up to 3 tries. Sometimes it's just a deer.
- **Encounters:** each turn choose one action, then the cryptid reacts. Every
  action is a short skill minigame:
  - **PHOTO - viewfinder:** steer the camera with the arrows, get the cryptid in
    the circle, press A. Unlocks the full Field Journal entry. +1 Clout.
  - **TRAP - timing bar:** press A while the marker is in the green. Uses a trap;
    success earns the card's Trap points and ends the encounter. A trapped or hunted cryptid is gone for good: its tracks stop appearing.
  - **HUNT - timing bar, twice in a row, faster:** earns the card's Hunt points and +2 Clout.
  - **SNEAK - red light, green light:** hold RIGHT to creep closer, freeze when the
    **?** appears. FAR -> NEAR -> CLOSE; everything gets easier up close.
  - **GEAR:** use an item. The one that matches the cryptid's weakness lowers
    Alert and makes your next try easier.
  - **LEAVE:** back away safely.
- **Difficulty:** each card number (Spot, Photo, Trap, Hunt) sets how hard that
  minigame is: a smaller green zone, a faster cryptid, a shorter warning. Being
  close and using the right gear make it easier; the menu shows Easy / Medium /
  Hard / Very hard.
- **Alert:** every action and every cryptid turn raises the Alert meter. When it
  fills, the cryptid escapes. Special abilities can push you back or make your
  hands shake.
- **Ranger station:** step on the door to restock traps and gear.
- **Southern Swamp:** the locals have the rumors here.
  - Gator Gus the airboat guide (end of the north boardwalk) - Skunk Ape, in the cypress swamp
  - Mama Jo the storyteller (next to the bait shop) - Rougarou, in the bayou shallows
  - Tyler (on the marsh boardwalk) - Lizard Man, in the marsh reeds
  - Warden Ruiz (bait shop) - tips
  - The bait shop restocks your gear. The Rougarou can't resist **Counting Beans**.
- **Making the news:** trap or hunt a cryptid and the front page of *The
  Timberline Gazette* spins onto the screen ("ELUSIVE DOGMAN CAPTURED!") with a
  photo, the story, a quote from the witness who told you about it, and your
  reward, to a victory fanfare.
- **Music:** a quiet theme while you explore and a tense heartbeat track during
  encounters. Turn the volume down from the MakeCode system menu.

## Project layout

| File | What it is |
|---|---|
| `main.ts` | Game logic: exploring, witnesses, tracking, encounters, journal |
| `minigames.ts` | The Spot, Photo, Trap/Hunt and Sneak minigames |
| `tunes.ts` | Background music: a small step sequencer and the songs |
| `newspaper.ts` | The newspaper front page shown after a capture |
| `data.ts` | Regions, cryptids, gear and witnesses. **Placeholder numbers** until the real cryptid CSV is added |
| `map.ts` | Generated tiles and tilemap. Don't edit by hand |
| `art.ts` | Generated placeholder sprites |
| `tools/pnw_forest.txt`, `tools/southern_swamp.txt` | The maps as text. Edit one, then run `python3 tools/build_map.py` |
| `tools/build_map.py` | Builds `map.ts` (all tiles and maps) from the text maps |
| `tools/build_art.py` | Builds `art.ts` |

## Placeholder data

Names and scroll epithets come from `scroll_epithets_v1.csv`. Targets, rewards,
abilities, weaknesses and field notes in `data.ts` are stand-ins. Rare cryptids
use the one known example (Spot 5 / Photo 7 / Trap 6 / Hunt 8, rewards 8 / 12).

#### Metadata (used for search, rendering)

* for PXT/arcade
<script src="https://makecode.com/gh-pages-embed.js"></script><script>makeCodeRender("{{ site.makecode.home_url }}", "{{ site.github.owner_name }}/{{ site.github.repository_name }}");</script>
