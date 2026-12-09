# Jötunn's Focus — Galdr Table Level 6 Improvement

**A lore-friendly Galdr Table level 6 upgrade for Valheim 1.0, inspired by the Deep North.**

Some endgame magical equipment requires a **level 6 Galdr Table** for its final upgrades, but vanilla building progression does not provide the necessary improvement.

**Jötunn's Focus** fills that gap with a buildable, Deep North-themed focusing instrument—rather than changing equipment statistics, upgrade costs, or difficulty.

> *Working with magical items sometimes requires great precision.*

## Features

- Adds **Jötunn's Focus**, a buildable **Galdr Table improvement** that increases a nearby Galdr Table by **one level** (level 5 → **level 6**).
- Features an original low-poly focusing instrument with a suspended frost-lit crystal, custom textures, build icon, and subtle animation.
- Integrates with Valheim's native `StationExtension` mechanics.
- Prevents duplicate focusing instruments from stacking additional station levels.
- Appears in the Hammer's **Crafting** category immediately after the Standing Loom.
- Preserves existing magical equipment upgrade recipes, costs, statistics, and vanilla progression requirements.

## Crafting recipe

<details>
<summary><strong>Show crafting recipe (Deep North spoilers)</strong></summary>

The recipe combines materials from the Deep North with established magical crafting resources, requiring players to progress into the endgame before constructing the improvement.

| Material | Amount |
|---|---:|
| Timberwood | 5 |
| Nornathread | 5 |
| Frostcores | 3 |
| Refined Eitr | 10 |

Timberwood provides the instrument's frame, Nornathread suspends and stabilizes the focusing mechanism, Frostcores concentrate its magical energy, and Refined Eitr powers the instrument.

</details>

## Building and use

1. Discover the required crafting materials in-game.
2. Equip the Hammer and navigate to **Crafting**.
3. Select **Jötunn's Focus**, located immediately after the Standing Loom.
4. Build the extension within **5 metres** of an existing Galdr Table.
5. With the four existing distinct improvements installed, Jötunn's Focus provides the additional station level needed to reach **Galdr Table level 6**.

Only one Jötunn's Focus contributes to each Galdr Table. Additional copies do not stack.

The improvement follows normal dismantling and material recovery rules.

## Installation

1. Install **BepInExPack Valheim**.
2. Place `JotunnsFocus.dll` inside `BepInEx/plugins/JotunnsFocus/` in your active game or mod-manager profile.
3. Launch Valheim through your modded profile.

The model, textures, and icon are embedded directly in the DLL. No separate Unity asset bundle is required.

**Dependencies:** BepInEx 5 only. Neither Warfare nor the Jötunn library is required.

**Multiplayer:** Install the same mod version on each player's client and the dedicated server. The plugin does not currently enforce matching versions during connection.

## Compatibility and support

- Designed for **Valheim 1.0 / Deep North** using **BepInEx 5**.
- If the focusing instrument does not appear, check `BepInEx/LogOutput.log` for messages from `Jötunn's Focus`, including registration errors or missing-material warnings.
- English text is used as the fallback where translations are unavailable.

For bug reports, feedback, or questions, contact **@Uhnmeyker on Discord** at https://discord.com/users/548965376160038913.