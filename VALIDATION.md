# Validation — 17 October 2026

## Completed

- Compiled the source using .NET SDK 8.0.425 against the supplied Libs directory: zero errors.
- Compiled against the installed game's unmodified managed assemblies: zero errors. This caught and corrected a private localization API hidden by the publicized reference DLLs.
- Both builds report two transitive reference-version warnings: System.Net.Http and System.IO.Compression. The plugin does not use those APIs.
- Inspected the supplied game's native station-extension lifecycle and station-level calculation. The plugin sets a unique piece name and m_stack=false so duplicate bellows are deduplicated through the normal extension system.
- Checked the native health-visual code: all three state references point to the custom model, avoiding null dereferences when damage changes its health state.
- Verified binary model parsing, finite positions/normals/UVs, index bounds, triangle winding against normals, compression weights, and noncollapsed triangles at both animation endpoints.
- Verified the GLB's headers, embedded-buffer bounds, matching triangle count and six animated mesh parts.
- Rendered and visually inspected the actual rest/compressed geometry. Corrected side-face orientation and overlapping rim surfaces.
- Confirmed the 128×128 runtime icon and five texture maps are complete.
- Confirmed the compiled DLL contains both required embedded resources: bellows.jbm and icon.rgba. The build script and model helper scripts passed syntax checks.

Reference assembly SHA-256 (supplied assembly_valheim.dll):
`CC7F8E305684F3214FA33C5250946EDFCCCD0FBC81D0B69A7CC934AC9408DC49`

## First Valheim test

Use a separate test world for the first build. No game files, installed plugins, characters or saves were modified during development.

1. Install the compiled DLL and launch through BepInEx. Check its log for `Registered JotunnsBellows_TB` and `Bellows available in Hammer / Crafting`. Missing-item messages mean that the required Deep North prefabs are absent or were renamed in that game build.
2. Discover/obtain Bloodgold, Moose Hide, Nornathread and Frostcores. Confirm the name, icon, final description and amounts 2/5/5/3 in Hammer > Crafting. Confirm a Black Forge is required to construct it.
3. Place one within 4 m of a Black Forge. Confirm its level rises by one. With the existing five distinct extensions, confirm level 6 becomes 7 and an existing level-7 equipment upgrade becomes available if all of its other requirements are met.
4. Place a second Jötunn's Bellows. Confirm it adds no further level. Remove both in turn and confirm the station returns to its previous level after the normal extension cache refresh.
5. Check the collider, placement clearance, repair/removal, rain exposure, and material recovery. Damage through the health thresholds and verify the mesh remains visible.
6. Use the forge; check the subtle compression and connection effect. Stop using it and verify it settles. Review the Bloodgold shader response, pixel texture scale, core glow, and dimensions beside vanilla extensions.
7. Save, quit to menu, re-enter, then switch to a second world and back. Verify persistence, no duplicate Hammer entries, and no null-prefab errors.
8. With the same DLL on two clients and a dedicated server, place/remove the piece, approach an existing piece, use the forge, disconnect/reconnect, and verify the extension and animation on both clients. Dedicated-server execution should skip mesh deformation.

## Not yet verified

Live game loading, Unity shader appearance, build discovery, resource drops, world persistence and two-client behavior require the above game tests. The included Blender import/export helpers require a Blender run. Ingredient IDs are supported by the looked-up item references and resolved defensively at runtime, but were not loaded from ObjectDB in a running game during this task. The native game visual hierarchy for forge_ext1 was not inspected in Unity; the clone/replacement must be verified at first launch.

This build has no custom damaged-state meshes, localized translations beyond English, or mod-version connection enforcement. These do not change the agreed recipe or station-level behavior.
