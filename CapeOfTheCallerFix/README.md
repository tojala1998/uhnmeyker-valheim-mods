# Cape of the Caller Fix

[Also published on Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/CapeOfTheCallerFix) · [Source on GitHub](https://github.com/tojala1998/uhnmeyker-valheim-mods/tree/main/CapeOfTheCallerFix)

**THIS ENTIRE MOD IS A SPOILER, IF YOU DON'T KNOW WHAT IT IS, LEAVE THE PAGE NOW**

The **Cape of the Caller** ordinarily requires a level 4 Galdr Table to craft, placing its final quality upgrade at **level 7**—two levels beyond what the vanilla game provides.

To address this inconsistency, **Cape of the Caller Fix** lowers the cape's initial Galdr Table requirement from level 4 to level 3, allowing it to reach **quality 4** at a level 6 Galdr Table.

This adjustment affects only the cape's crafting-station requirements. Its crafting materials, upgrade costs, statistics, and maximum quality remain unchanged.

## Features

- Lowers the Cape of the Caller's initial Galdr Table requirement from **level 4 to level 3**.
- Preserves the normal one-level increase in crafting-station requirements for each quality upgrade.
- Allows the cape to reach **quality 4** at a level 6 Galdr Table.
- Brings the cape's crafting progression in line with other Deep North magical equipment.
- Makes no changes to other equipment or crafting recipes.

## Crafting requirements

| Quality | Vanilla Galdr Table | With Cape of the Caller Fix |
|---|---:|---:|
| Quality 1 (Craft) | Level 4 | Level 3 |
| Quality 2 | Level 5 | Level 4 |
| Quality 3 | Level 6 | Level 5 |
| Quality 4 | Level 7 | Level 6 |

## The missing Galdr Table improvement

**There is another problem: Valheim 1.0 does not provide a way to reach Galdr Table level 6 through normal building progression.** Even with this fix installed, you cannot fully upgrade the cape using vanilla crafting stations alone.

To address this, I recommend my companion mod, **[Jötunn's Focus](https://valheim.hexium.gg/mods/Uhnmeyker/JotunnsFocus)**, which adds a lore-friendly, buildable Galdr Table improvement that raises the station from level 5 to **level 6**.

With both mods installed, the Cape of the Caller can reach **quality 4** without changing its upgrade costs or equipment statistics.

**Cape of the Caller Fix works independently of Jötunn's Focus**, but you'll need a Galdr Table improvement mod to access the final upgrade through normal gameplay.

## Installation

1. Install **BepInExPack Valheim**.
2. Place `CapeOfTheCallerFix.dll` inside `BepInEx/plugins/CapeOfTheCallerFix/` in your active game or mod-manager profile.
3. Launch Valheim through your modded profile.

**Dependencies:** BepInEx 5 only. Neither Jötunn nor Jötunn's Focus is required.

## Compatibility and support

- Designed for **Valheim 1.0 / Deep North** using **BepInEx 5**.
- Changes only the Cape of the Caller's Galdr Table crafting-station requirement.
- Compatible in principle with mods that add Galdr Table improvements.
- Other mods modifying the same recipe may override or conflict with this adjustment.
- If the change does not appear, check `BepInEx/LogOutput.log` for messages from `Cape of the Caller Fix`.

For bug reports, feedback, or questions, contact **@Uhnmeyker on Discord** at https://discord.com/users/548965376160038913.

## Building from source

Requires the .NET SDK 8 and these reference DLLs, which are **not** included in this repository (they come from your own Valheim install and BepInEx 5; `assembly_valheim.dll` must be a **publicized** copy, because the source patches a private game method and will not compile against the stock DLL):

- `BepInEx.dll`
- `0Harmony.dll`
- `assembly_valheim.dll`
- `UnityEngine.dll`
- `UnityEngine.CoreModule.dll`

1. Copy `Local.Build.props.example` to `Local.Build.props` and set `LibsPath` to the folder holding those DLLs (or put them in a `lib\` folder next to the project file, or pass `-p:LibsPath=...` on the command line).
2. Run `dotnet build -c Release`.
3. The result is `bin\Release\netstandard2.1\CapeOfTheCallerFix.dll`. Install it under `BepInEx\plugins\<ModName>\`.

The `package\` folder holds the manifest, README, changelog and icon exactly as published on Hexium.

## License

MIT. See `LICENSE`.
