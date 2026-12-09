# Build and technical notes (progression details)

Use .NET SDK 8 and your legally installed Valheim 1.0.20 managed libraries plus BepInEx 5 core libraries. No game DLLs are distributed.

```powershell
dotnet build JotunnsFocus.csproj -c Release -p:LibsPath="C:\path\to\Libs"
```

Or copy `Local.Build.props.example` to `Local.Build.props` and set `LibsPath` there. `GameLibsPath` defaults to `LibsPath` and can point at a separate folder for the Valheim assemblies. Output: `bin/Release/netstandard2.1/JotunnsFocus.dll`. Copy only that DLL to a test profile’s `BepInEx/plugins/JotunnsFocus/` directory.

Optional model regeneration: Python 3 with NumPy and Pillow, then `python ModelSource/generate.py`. The generated JBM mesh, textures, and raw RGBA icon are embedded in the DLL. Unity Editor and asset bundles are not required. Textured OBJ/MTL, seven texture PNGs, and an animated GLB are included for editing and preview; Y is up and dimensions are metres. Animation operates on the crystal transform, without modifying shared mesh data.

Recipe: 8 Timberwood (`Frostwood`), 5 Bloodgold (`Gold`), 3 Frostcores (`FrostCore`), 1 Hexen Trophy (`TrophyJotunWitch`). Missing ingredients disable the recipe. The proven Bellows menu logic appends the entry if Standing Loom is missing.

The Hexen Trophy prefab and its `$item_trophy_jotunwitch` localization token were verified in the installed Valheim 1.0.20 assets. The game's English localization maps that token to "Hexen Trophy". This recipe replaces the earlier Nornathread and Refined Eitr requirements. All four ingredients use native resource recovery on removal; the new costs still need an in-game build/removal check.

Prefab: `JotunnsFocus_TB`; plugin ID: `tyler.jotunnsfocus`. Registration adapts the existing Bellows architecture: clone an inactive native station-extension template before ZNetScene builds its lookup, replace visuals, reconnect recipe after ObjectDB loading/copy, and inject localization after language changes. The working Bellows 1.0.4 source is the runtime baseline. Standing Loom is the donor; Galdr Table is `piece_magetable`. The donor supplies placement rules, network persistence, destruction/build effects, and extension connection effects. Two box colliders cover the table body and upper crystal assembly. Model envelope is approximately 1.28 m wide, 0.87 m deep and 2.32 m tall; the work surface is 1.29 m high. The crystal pivot is 1.82 m high, with ±1.5 cm float and 8 degrees/second rotation. A short-range, shadowless blue point light illuminates the working area on clients. Health-state references all use the same original model; no separate damaged geometry.

Native `StationExtension.FindExtensions` deduplicates by localized name key with `m_stack=false`. `CraftingStation.GetLevel` returns 1 plus attached extension count. No global level patches, forced level 6, or item upgrade patches are used. Other extension mods may increase total station level. Another mod that rewrites the menu later can change ordering.

The crystal’s curved support arm, mounting brackets, corner plates and leg shoes use Bloodgold, represented by an original warm copper-gold texture and metallic response.

Materials are original pixel textures on a cloned donor shader material; no game art or meshes are embedded. Verified game material names are documented in Validation/. Actual shader appearance/emission needs the live visual test. English text falls back for every language; translations and connection-version enforcement are not included. Cosmetic animation is local and not network-synchronized.

The table mesh has 2,866 triangles batched into seven renderers. No additional runtime dependency is required. The no-mipmap texture reader is byte-for-byte identical in source to the working 0.1.1 baseline.
