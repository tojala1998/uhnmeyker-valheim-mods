# Jötunn's Focus — Galdr Table Level 6 Improvement

[Also published on Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/JotunnsFocus) · [Source on GitHub](https://github.com/tojala1998/uhnmeyker-valheim-mods/tree/main/JotunnsFocus)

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

See `BUILD.md` for technical notes and `VALIDATION.md` for what has been tested. The model can be regenerated with `python ModelSource/generate.py` (Python 3, NumPy and Pillow).

1. Copy `Local.Build.props.example` to `Local.Build.props` and set `LibsPath` to the folder holding those DLLs (or put them in a `lib\` folder next to the project file, or pass `-p:LibsPath=...` on the command line).
2. Run `dotnet build -c Release`.
3. The result is `bin\Release\netstandard2.1\JotunnsFocus.dll`. Install it under `BepInEx\plugins\<ModName>\`.

The `package\` folder holds the manifest, README, changelog and icon exactly as published on Hexium.

## License

MIT. See `LICENSE`.
