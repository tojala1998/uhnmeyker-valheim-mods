# Validation — 21 October 2026

## Verified offline

- Compiles against the installed, unmodified Valheim 1.0.20 game assemblies using SDK 8.0.425. Two upstream transitive reference-version warnings (System.Net.Http and System.IO.Compression); neither API is used by the plugin.
- Installed assembly `Version.CurrentVersion` explicitly initializes `new GameVersion(1, 0, 20)`. Steam app manifest reports build 25909357.
- Extracted the actual prefab assets from the installed game’s SoftRef bundle, not a web database. Confirmed exact recipe prefab names, item localization tokens, Galdr Table and Standing Loom settings. See Validation/game-evidence.json. The item ID for Timberwood is Frostwood, not Timberwood.
- Inspected actual StationExtension and CraftingStation implementations: unique extension name plus m_stack=false prevents duplicate level contributions; station level is 1 + attached extension count. Distance comparison is strictly less than the configured 4 metres.
- Native prefab cloning, resource wiring, localization, database-copy hooks and health-state references follow the available Bellows source. The Bellows 1.0.4 menu logic inserts once directly after Standing Loom, with its original append fallback if that entry is absent. Inspected native PieceTable.UpdateAvailable: it traverses m_pieces in order and appends pieces to their category list, preserving this insertion order.
- Original embedded mesh/icon are reproducible; validate_assets.py checks binary structure, finite vertex data, normals, triangle bounds/winding and complete assets. DLL manifest includes both assets.

## Pending live checks — release blockers

The user's first 0.1.0 game test loaded the plugin but failed registration with `LoadRawTextureData: not enough data provided`. Version 0.1.1 copies the corrected Bellows 1.0.4 texture reader exactly: RGBA32 textures are created without mipmaps and applied without generating them. The embedded assets contain only base-level pixels, matching that reader. The user subsequently confirmed 0.1.1 functions properly in game and approved the later table model's appearance and 0.1.3 recipe display. This does not complete the broader gameplay checklist below. The corrected 0.1.4 description awaits an in-game visual check. No existing game/save installation was modified by this task. Offline code inspection is not proof of live gameplay.

1. In a separate backed-up test world/profile, launch with BepInEx 5 and this DLL. Check for registration and recipe-ready log entries, and no exceptions.
2. Discover the recipe resources. Check name, exact description, icon and quantities: 8 Timberwood, 5 Bloodgold, 3 Frostcores and 1 Hexen Trophy. Confirm these amounts are consumed on construction and recovered on removal. Verify Hammer > Crafting order directly after Standing Loom, and Galdr Table construction requirement.
3. With all four native table improvements present, place Focus within 4 m: confirm 5 → 6. Place a second: level remains 6. Remove one, then both: check native refresh and level return. Test beyond range and with other extension mods.
4. Compare model scale, frost emission, runic marks, gentle float/rotation and connection effect with native pieces. Check placement ghost, clearance, floor support, collider, repair, damage thresholds, rain, removal and resource recovery.
5. Save/reload, return to menu, switch worlds twice, reconnect; ensure persistence and exactly one menu entry. Check material references after transitions.
6. Two clients and a dedicated server with matching DLLs: build/remove/repair, reload nearby pieces, reconnect, check levels on both clients, and inspect logs. Confirm headless execution skips animation.
7. Check desired equipment upgrades at level 6 using normal resource/progression rules. The mod does not change any item’s maximum quality or required station levels.

Check all blockers and resolve findings before assigning the initial public version 1.0.0. This package is private development version 0.1.4; no Thunderstore release manifest is included.

## Table model 0.1.2 checks

- Reviewed actual textured mesh renders from front, rear and above. Corrected hidden leg markings and disconnected side-bracket rods.
- 2,866 triangles, seven materials and seven renderers. Validated finite geometry, unit normals, winding and complete binary textures without mipmaps.
- Checked all mesh vertices against the two placement colliders; checked the crystal at 146 rotation/float combinations for clearances from the top, bottom and side holders and rear brace.
- Validated GLB lengths, buffer/accessor bounds and triangle parity with the runtime model.
- Compiled against unmodified 1.0.20 assemblies: zero errors, same two upstream reference warnings.
- The runtime texture reader exactly matches the working 0.1.1 source. Native registration, recipe, localization lifecycle, menu ordering and station behavior are retained.
- Still pending: new-model Valheim lighting/material appearance, collision feel, screenshot comparison, and the broader save/reload/multiplayer checks listed above. User confirmation of 0.1.1 is not treated as completion of every checklist item.

## Recipe revision 0.1.3 checks

- Verified `TrophyJotunWitch` and its ItemDrop name token from the installed game's SoftRef bundle, then resolved the token to "Hexen Trophy" in the installed English localization. See Validation/game-evidence.json.
- Updated the four native requirements to 8 Timberwood, 5 Bloodgold, 3 Frostcores and 1 Hexen Trophy.
- The approved model and texture-loading code are identical to 0.1.2. The prefab identity and native station behavior are retained.
- The revised recipe still needs live discovery, resource consumption and recovery checks. Public release remains pending.

## Description correction 0.1.4

- Replaced the old description in the localization value compiled into the plugin: "Galdr Table improvement – This crystal draws magic into a fine point. The rest requires a steady hand."
- Updated the README to match; confirmed the new text in the rebuilt DLL and packaged DLL.
- User approved the 0.1.3 recipe display. Resource consumption/recovery and the remaining gameplay checks above are still pending.
- Restart the game with the replacement DLL, then inspect the Hammer tooltip to verify the new wording and line wrapping.
