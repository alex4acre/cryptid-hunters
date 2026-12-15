
> Open this page at [https://alex4acre.github.io/cryptid-hunters/](https://alex4acre.github.io/cryptid-hunters/)

# Cryptid Hunters

A top-down cryptid-hunting adventure for MakeCode Arcade. Explore the wilds,
follow tracks, and photograph, trap or hunt legendary creatures to fill your
Field Journal.

**Prototype:** one region (Pacific Northwest forest) and three cryptids:
Bigfoot, Dogman and Thunderbird.

## Play it

1. Open https://arcade.makecode.com
2. Choose **Import**, then **Import URL**, and paste this repository's GitHub URL.
3. The game opens in the JavaScript editor and runs in the simulator.

## How to play

| Control | Exploring | Encounter |
|---|---|---|
| Arrows | Walk | Move the menu cursor |
| A | — | Choose an action |
| B | Open the Field Journal | Back out of the gear menu |

- **Tracking:** walking through **deep forest** (Bigfoot), **brush** (Dogman) or
  **rocky ridges** (Thunderbird) can turn up tracks. Walk onto them to roll
  **Spot**. Miss, and the trail continues with +1 to the next Spot roll, for up
  to 3 tries. Sometimes it's just a deer.
- **Encounters:** each turn choose one action, then the cryptid reacts.
  - **PHOTO:** unlocks the full Field Journal entry. +1 Clout.
  - **TRAP:** uses a trap. Success earns the card's Trap points and ends the encounter.
  - **HUNT:** the hardest roll. Earns the card's Hunt points and +2 Clout.
  - **GEAR:** use an item. The one that matches the cryptid's weakness lowers
    Alert and gives +3 to your next roll.
  - **SNEAK:** roll Spot to move closer. FAR → NEAR → CLOSE, +1 to all rolls per step.
  - **LEAVE:** back away safely.
- **Alert:** every action and every cryptid turn raises the Alert meter. When it
  fills, the cryptid escapes. Special abilities can push you back or shake your nerve.
- **Rolls:** d10 + bonuses must meet the card's target (shown as "need 7+").
- **Ranger station:** step on the door to restock traps and gear.

## Project layout

| File | What it is |
|---|---|
| `main.ts` | Game logic: exploring, tracking, encounters, journal |
| `data.ts` | Cryptid stats and gear. **Placeholder numbers** until the real cryptid CSV is added |
| `map.ts` | Generated tiles and tilemap. Don't edit by hand |
| `art.ts` | Generated placeholder sprites |
| `tools/pnw_forest.txt` | The map as text. Edit it, then run `python3 tools/build_map.py` |
| `tools/build_map.py` | Builds `map.ts` from the text map |
| `tools/build_art.py` | Builds `art.ts` |

## Placeholder data

Names and scroll epithets come from `scroll_epithets_v1.csv`. Targets, rewards,
abilities, weaknesses and field notes in `data.ts` are stand-ins. Rare cryptids
use the one known example (Spot 5 / Photo 7 / Trap 6 / Hunt 8, rewards 8 / 12).

#### Metadata (used for search, rendering)

* for PXT/arcade
<script src="https://makecode.com/gh-pages-embed.js"></script><script>makeCodeRender("{{ site.makecode.home_url }}", "{{ site.github.owner_name }}/{{ site.github.repository_name }}");</script>
