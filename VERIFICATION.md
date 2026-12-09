# Release package 1.0.0

The user confirmed that the 1.0.3 geometry and appearance look good. The supplied game log confirms six-piece registration and successful placements. The subsequent preview-only RandomMaterialValues guard has compiled but has not been confirmed with a new game log.

Stone Hammer icons now render at 256 x 256 with an upright front-corner view, crisp normals, and reduced bump/specular/noise on temporary mesh/material copies. World meshes and materials are unchanged. No new in-game screenshot of these icons is available, so their final visual appearance remains unverified.

Version metadata is reset to 1.0.0 for the first public release as requested. The release ZIP contains UTF-8 Markdown/JSON, a 256 x 256 PNG, metadata at the root and one plugin DLL. The source archive retains the technical verification history below. No package has been uploaded.

# Local test 1.0.4 - Grausten preview log

The supplied 1.0.3 log confirms successful registration of all six pieces and placement of corner pieces. The user reports the visuals look good. Four errors identify staircorners_grausten_outer without the placed-instance (Clone) suffix.

The exact error string comes from RandomMaterialValues.Start in the installed game assembly. Player.SetupPlacementGhost instantiates the preview with ZNetView.m_forceDisableInit; ZNetView.Awake then destroys its own component. Player renames the ghost to the prefab name. RandomMaterialValues.Start subsequently logs the missing network component. This matches the supplied timing and object names; no stack trace was supplied.

A narrowly scoped Harmony prefix now skips that material component's Start only when the object is a Stair Corners placement ghost and has no ZNetView. Actual placed instances, objects with a network component and unrelated prefabs run the original method. This preserves Grausten's network-seeded material variation on real pieces and avoids starting an unnecessary preview check loop.

Build passes against installed non-publicized game assemblies. Mesh resources are unchanged. The corrected build has not been run in-game; confirm selecting and repeatedly placing both Grausten corners no longer adds Missing nview errors. Multiplayer remains unverified.

Other log messages concern LoxChest shader properties, frost-foundry sound networking, audio/font assets and Jotunn asset-name ambiguity. They do not name Stair Corners, and this patch does not attempt to fix them.

---

# Local test 1.0.3 - Outer joins

The user reported flickering and a line between connected outer corners. Inspection confirmed the imported outer mesh extends 0.02128 m beyond each nominal joining plane. Snapped opposing corners can overlap by approximately 0.04256 m. Their joining surface normals also lean into the closing side walls.

The generator now fits only overhanging edge positions to the joining planes, removes six triangles that collapse during that fit, and adjusts/symmetrizes joining surface normals. Outer output: 660 per-face vertices, 220 triangles. UV coordinates and the original stair profile are retained. Separate closing-wall normals remain intact.

The outer join regression checks verify no footprint overlap, no degenerate triangles, unit normals and 91 matching tread/riser/bevel vertex normals across a quarter-turned adjacent outer corner. Inner meshes and the collider resource are byte-identical to 1.0.2. Build passes with zero warnings/errors. This establishes mesh-data correction, not a successful in-game render. Residual texture seams, weather response and connections to vanilla straight stairs require in-game verification.

The install ZIP is checked for valid UTF-8 Markdown and JSON. No live profile was modified. Replace the prior DLL and restart; existing identifiers are retained. All clients/server must use the same local test version. The first public release remains planned as 1.0.0.

---

# Version 1.0.2 verification update

The user reports and screenshots show remaining shading differences in all three materials in 1.0.1. Its UV-only correction was insufficient.

The generated inner mesh had constant geometric normals on each face. The installed vanilla stone stair instead has strongly varying smoothed vertex normals over every tread. For example, a horizontal tread vertex has normal (0.57735, 0.57735, -0.57735), whereas the generated mesh used (0, 1, 0). This is a verified mesh-data mismatch, not proof that it explains every screenshot artifact.

The new generator clips each arm into the measured vanilla triangle shading fields, transfers their normals, normalizes the resulting vertex normals, and blends the two reflected normals on the shared diagonal. It retains the original stair envelope. Stone and Grausten use the stone fields; Black Marble uses its separately inspected vanilla stair fields. Black Marble's top tread and tiny edge offsets are fitted to the existing nominal corner profile, so this is an adaptation rather than an exact copy of the vanilla mesh.

New meshes: Stone/Grausten inner 506 vertices, 252 triangles; Black Marble inner 452 vertices, 202 triangles. Shading checks compare generated normals to the measured fields, verify mirrored arms, unit normals and equal diagonal normals. Both meshes pass 1,849 surface samples and the UV/tangent-basis checks. Outer visual and collider resources are byte-identical to 1.0.1. The project builds with zero warnings/errors; menu logic tests pass.

The new/worn/broken material references remain the corresponding vanilla materials. The reused outer normals were retained; no outer visual correction is claimed. Normal-map response, wetness, weather and all three damage states still require a normal game session to verify. No successful new in-game render was obtained, and the live profile was not modified.

Replace the prior DLL and restart. Existing Stair Corners placements retain their identifiers; update every client and server to the same patch version. Do not interpret the historical checks below as verification of the final appearance of 1.0.2.

---

# Version 1.0.1 verification update

The user confirmed in-game placement, menu position and collision for 1.0.0, and reported visible texture/lighting defects on Stone and Grausten inner corners. Black Marble appeared correct.

The original inner mapping extrapolated UV planes from outer-corner triangles (including possible underside matches) and used negative planar UVs on side faces. These coordinates entered unused regions of the stone texture atlas. The corrected mapping uses measured exposed vanilla straight-stair strips for each tread/riser/bevel and bounded masonry islands for the sides and bottom. These UVs also provide a consistent normal-map tangent basis for Grausten.

Sampling the actual installed stone texture at 23,040 barycentric points found 3,130 blank texel samples with the old mapping and zero with the revised mapping. All visual triangles have nonzero UV area. Vertex positions, vertex normals and triangle indices are byte-for-byte unchanged. Outer assets and collision data remain unchanged. Unity recalculates tangents from the corrected UVs when loading the mesh.

Black Marble new, worn and broken states were traced through the actual vanilla prefab: every renderer in those states uses `blackmarble`, whose triplanar/world-position mapping is enabled. `blackmarble_movable` belongs to other referenced objects, not these wear states. The mod continues to use the original materials for all three materials and wear states.

The revised DLL compiles against the installed game. Final visual appearance under Valheim's lighting has not been rechecked in-game. The prior runtime launch limitations below still apply. Replace the existing DLL and restart; existing corner placements use the same prefab identifiers and do not need rebuilding. Update server and clients together because patch versions are enforced.

---
# Verification record — 2026-10-17

## Passed

- Inspected the supplied ZIP's C# project, registration code, recipes, localization, license and compiled Unity bundle (Unity 6000.0.75f1).
- Decoded the actual `stone_stair_corner` hierarchy, mesh, material references, collider, wear component and five snap transforms.
- Inspected the installed game's actual stone, black marble and Grausten stair prefabs and material assignments. Confirmed exact prefab identifiers, resources, height, footprint, crafting station, health and support settings. The current Grausten identifier is `piece_grausten_stonestair`.
- Built Release/net48 against the installed, non-publicized `assembly_valheim.dll`, supplied Unity/BepInEx libraries, Jotunn 2.30.2 and the supplied Newtonsoft.Json DLL. Final build: zero warnings, zero errors.
- Outer mesh: 384 vertices, 226 triangles. Inner mesh: 322 vertices, 160 triangles. No degenerate triangles, non-finite coordinates, or face-normal/winding mismatches in either visual mesh. The source outer collider's convex topology is normalized to the nominal 2 m footprint and 1 m rise to eliminate its 5.6 cm high-tip overshoot.
- 1,849 downward ray samples through the inner visual surface agree with the concave maximum of the two measured stair profiles. UV values are finite and bounded.
- 441 downward ray samples through the corrected outer collider agree with its intended convex ramp surface; its bounds are exactly 2 m × 1 m × 2 m.
- 300 shuffled menu cases verify inner/outer adjacency and preservation of unrelated ordering. Additional cases verify idempotence, hidden-piece behavior and absent-parent behavior. These are isolated logic tests, not rendered game-menu tests.
- Visually inspected the geometry-only preview included in the project. It does not show Valheim shaders or textures.
- The install package includes one plugin DLL and only the requested three mesh resources and six registered piece definitions. No other MissingPieces content is registered or embedded.

## Runtime attempt and limits

An isolated headless client launch used a temporary BepInEx folder, explicit temporary save directory and a diagnostic plugin. It terminated before BepInEx logging began. A vanilla control launch reached Unity but failed Steam initialization. No successful Stair Corners runtime test was obtained, and no normal world or live mod profile was used.

The diagnostic plugin was prepared to check registrations, recipes, support inheritance, snap counts, collision surfaces, damage-state references and actual patched menu ordering, but **did not execute**. It is not included in the install package.

Consequently the following remain unverified: successful plugin startup in a normal game session; final texture scale/orientation and shader appearance for all three materials; icon generation; snap usability in every rotation; actual PhysX cooking and character traversal; damage/repair and effects; support propagation; save/reload; dedicated-server loading; client/server version enforcement and network synchronization. Compilation and offline tests do not establish these behaviors.

## In-game acceptance checklist

1. In a test profile/world, confirm the log reports `Registered exactly six Stair Corners pieces (1.0.0).` and no Stair Corners errors. Confirm exactly six new entries with the agreed names.
2. Open Hammer > Building and each material filter. Confirm each vanilla stair is followed by Inner Corner then Outer Corner. Unlock each material normally and verify cost, station, refund and availability.
3. Build each material as straight + outer + straight and straight + inner + straight. Test all four quarter-turns, upper floor joins, bottom foundation joins and stacking to a second stair tier. Check seams and texture orientation.
4. Walk, run and jump up/down both arms and across each seam. Stand in the inner low corner: no invisible platform should bridge it. Check the outer collider's corrected top floor join.
5. Apply damage, repair and dismantle every piece. Check new/worn/broken materials, support colors, support transfer to adjoining pieces, hit/destruction effects and full resource refunds.
6. Save, quit and reload. Confirm all six remain correctly positioned and oriented.
7. Repeat placement, damage, removal and reload with two clients on a dedicated server. Verify a missing or mismatched Stair Corners version is rejected.

## Known design limits

No corner-shaped snow overlays, no custom crumbled Black Marble mesh, no automatic migration of old MissingPieces placements, and no translations beyond English fallback. Other mods may reorder Hammer lists after this mod's patches.

## Reference documentation

- [Jotunn pieces and PieceTables](https://valheim-modding.github.io/Jotunn/tutorials/pieces.html): prefab lifecycle and usage tags; implementation was checked against the supplied Jotunn DLL.
- [UnityPy](https://github.com/K0lb3/UnityPy): extraction of the supplied Unity bundle.
- [Unity Doorstop](https://github.com/NeighTools/UnityDoorstop): isolated launch arguments used for the unsuccessful runtime probe.

