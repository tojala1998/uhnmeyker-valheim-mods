> Development-time README kept for its testing checklist. The published description is in the main README.md.

# Cape of the Caller Fix

**A focused Galdr Table crafting-requirement adjustment for Valheim 1.0.**

This standalone BepInEx 5 mod changes only one recipe's required crafting-station level. It does **not** add any Galdr Table upgrades and can be used without Jötunn's Focus.

## What changes

<details>
<summary><strong>Show equipment details (Deep North spoilers)</strong></summary>

The **Cape of the Caller** ordinarily starts at Galdr Table level 4, meaning its quality-4 upgrade requires level 7. This mod lowers the **base recipe requirement from level 4 to level 3**, so the requirements become:

| Quality | Vanilla | With this mod |
|---|---:|---:|
| Q1 (craft) | 4 | 3 |
| Q2 | 5 | 4 |
| Q3 | 6 | 5 |
| Q4 | 7 | 6 |

All ingredients, upgrade costs, equipment attributes, and maximum quality are unchanged. This mod **does not** increase the maximum Galdr Table level; you still need an appropriate station improvement to reach level 6.

</details>

## Installation

1. Install **BepInExPack Valheim 5**.
2. Place `CapeOfTheCallerFix.dll` in `BepInEx/plugins/CapeOfTheCallerFix/`.
3. Launch the game and load a world. Check `BepInEx/LogOutput.log` for `Cape of the Caller Galdr Table requirement changed 4 -> 3`.

**Dependencies:** BepInEx 5 only. Jötunn's Focus is **not** required.

## Compatibility

Designed for Valheim 1.0.20. If another mod already changes the same recipe to a level other than 4 or 3, this plugin leaves it alone rather than overriding that unknown modification. Apply the fix on every client where crafting recipes need to match; verify multiplayer behavior in game before publishing.

## Testing checklist

- Verify plugin loads and logs the recipe adjustment on the first world load.
- Verify cape Q1/Q2/Q3/Q4 requirements are 3/4/5/6.
- Confirm original ingredients and upgrade amounts are unchanged.
- Confirm all other equipment recipes remain unchanged.
- Repeat after exiting to the main menu and loading again.
