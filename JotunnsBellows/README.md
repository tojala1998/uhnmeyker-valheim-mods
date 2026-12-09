# Jötunn's Bellows — Black Forge Level 7 Improvement

[Also published on Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/JotunnsBellows) · [Source on GitHub](https://github.com/tojala1998/uhnmeyker-valheim-mods/tree/main/JotunnsBellows)

**A lore-friendly Black Forge level 7 upgrade for Valheim 1.0, inspired by the Deep North.**

Valheim's Ashlands and Deep North equipment can show quality level 4 upgrades that require a **level 7 Black Forge**, but the vanilla building progression does not provide a corresponding Black Forge improvement. It's a conspicuous omission in the 1.0 endgame.

**Jötunn's Bellows** fills that gap with a buildable, Deep North-themed station extension—rather than changing weapon stats, upgrade costs, or difficulty.

> *A little magic in these bellows helps even the hottest forge burn hotter.*

## Features

- Adds **Jötunn's Bellows**, a buildable **Black Forge improvement** that increases a nearby Black Forge by **one level** (level 6 → **level 7**).
- Features an original low-poly bellows model, pixel-style textures, custom build icon, and subtle pumping animation.
- Integrates with Valheim's native `StationExtension` mechanics.
- Prevents duplicate bellows from stacking additional station levels.
- Appears in the Hammer's **Crafting** category immediately after the Black Forge Smith's Aprons.
- Preserves existing equipment upgrade recipes, costs, statistics, and vanilla progression requirements.

## Crafting recipe

<details>
<summary><strong>Show crafting recipe (Deep North spoilers)</strong></summary>

The recipe draws on materials from both **Mörkhalla** and the **Winding Tunnels**, ensuring that players must progress reasonably far into the Deep North before they can craft the improvement.
| Material | Amount |
|---|---:|
| Moose Hide | 5 |
| Nornathread | 5 |
| Frostcores | 3 |
| Bloodgold | 2 |

The bellows' Moose Hide forms its airtight chamber, Nornathread reinforces its seams, Frostcores provide magical temperature regulation, and Bloodgold strengthens its frame and fittings.

</details>

## Building and use

1. Discover the required crafting materials in-game.
2. Equip the Hammer and navigate to **Crafting**.
3. Select **Jötunn's Bellows**, located after the Black Forge Smith's Aprons.
4. Build the extension within **4 metres** of an existing Black Forge.
5. With the five existing distinct improvements installed, Jötunn's Bellows provides the additional station level needed to reach **Black Forge level 7**.

Only one Jötunn's Bellows contributes to each Black Forge. Additional copies do not stack.

The improvement follows normal dismantling and material recovery rules.

## Installation

1. Install **BepInExPack Valheim**.
2. Place `JotunnsBellows.dll` inside `BepInEx/plugins/JotunnsBellows/` in your active game or mod-manager profile.
3. Launch Valheim through your modded profile.

The model, textures, and icon are embedded directly in the DLL. No separate Unity asset bundle is required.

**Dependencies:** BepInEx 5 only. Neither Warfare nor the Jötunn library is required.

**Multiplayer:** Install the same mod version on each player's client and the dedicated server. The plugin does not currently enforce matching versions during connection.

## Compatibility and support

- Designed for **Valheim 1.0 / Deep North** using **BepInEx 5**.
- If the bellows do not appear, check `BepInEx/LogOutput.log` for messages from `Jötunn's Bellows`, including registration errors or missing-material warnings.
- English text is used as the fallback where translations are unavailable.

For bug reports, feedback, or questions, contact **@Uhnmeyker on Discord** at https://discord.com/users/548965376160038913.

## Building from source

Requires the .NET SDK 8 and these reference DLLs, which are **not** included in this repository (they come from your own Valheim install and BepInEx 5):

- `BepInEx.dll`
- `0Harmony.dll`
- `assembly_valheim.dll`
- `assembly_utils.dll`
- `assembly_guiutils.dll`
- `UnityEngine.dll`
- `UnityEngine.CoreModule.dll`
- `UnityEngine.PhysicsModule.dll`

Optionally run `.\build.ps1 -Package` to produce a Hexium/Thunderstore-style zip in `dist\`.

1. Copy `Local.Build.props.example` to `Local.Build.props` and set `LibsPath` to the folder holding those DLLs (or put them in a `lib\` folder next to the project file, or pass `-p:LibsPath=...` on the command line).
2. Run `dotnet build -c Release`.
3. The result is `bin\Release\netstandard2.1\JotunnsBellows.dll`. Install it under `BepInEx\plugins\<ModName>\`.

The `package\` folder holds the manifest, README, changelog and icon exactly as published on Hexium.