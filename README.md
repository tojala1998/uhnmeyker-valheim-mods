# Valheim mods by Uhnmeyker

Source for my Valheim mods, one folder per mod, with shared build settings at the root. Each mod's own `README.md` is the page published on Hexium, plus build notes. All of them are on Hexium: **[valheim.hexium.gg/teams/Uhnmeyker](https://valheim.hexium.gg/teams/Uhnmeyker)**.

| Folder | Mod | Version | License | Hexium |
|---|---|---|---|---|
| [`JotunnsBellows`](JotunnsBellows) | Black Forge Level 7: a Deep North-themed Black Forge improvement | 1.0.4 | MIT | [Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/JotunnsBellows) |
| [`JotunnsFocus`](JotunnsFocus) | Galdr Table Level 6: a Deep North-themed Galdr Table improvement | 1.0.0 | MIT | [Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/JotunnsFocus) |
| [`StairCorners`](StairCorners) | Six matching inner and outer stair corners for Stone, Black Marble and Grausten (a MissingPieces fork) | 1.0.0 | WTFPL (upstream's) | [Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/StairCorners) |
| [`CapeOfTheCallerFix`](CapeOfTheCallerFix) | Lowers the Cape of the Caller crafting requirement so quality 4 works at a level 6 Galdr Table | 1.0.0 | MIT | [Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/CapeOfTheCallerFix) |
| [`DebugFlyAnimationToggle`](DebugFlyAnimationToggle) | Unofficial Zen.ModLib addon that toggles its debug-fly animation | 1.0.0 | MIT | [Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/DebugFlyAnimationToggle) |
| [`ServerDevcommands-VanillaItemPickup`](ServerDevcommands-VanillaItemPickup) | Fork of JereKuusela's Server Devcommands that leaves vanilla auto-pickup alone | 1.115.1 | Unlicense (upstream's) | [Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/Server_devcommands_VanillaItemPickup) |

There is no license at the repository root: each folder carries the license that applies to it. Forks keep their upstream attribution (see each folder's `README.md` and notices).

## Building

1. Install the .NET SDK 8.
2. Put the reference DLLs in `Libs/` (the contents are not committed): see [`Libs/README.md`](Libs/README.md). To keep them elsewhere, or to point at a specific game install or mod-manager profile, copy `Environment.props.example` to `Environment.props`.
3. Build everything, or one mod:

```
dotnet build uhnmeyker-valheim-mods.sln -c Release
dotnet build JotunnsBellows\JotunnsBellows.csproj -c Release
```

Things to know:

- **CapeOfTheCallerFix** needs a *publicized* `assembly_valheim.dll`; the other mods build against the stock one.
- **StairCorners** also needs `ProfilePath` in `Environment.props`: a Gale or r2modman profile that has Jotunn and Newtonsoft.Json installed.
- **StairCorners** and **ServerDevcommands-VanillaItemPickup** target .NET Framework 4.8: install the .NET Framework 4.8 Developer Pack, or restore the NuGet package `Microsoft.NETFramework.ReferenceAssemblies.net48` and point `FrameworkPathOverride` at it. The Server Devcommands fork also restores `ILRepack.Lib.MSBuild.Task` and `YamlDotNet` from NuGet.
- **DebugFlyAnimationToggle** needs `Zen.ModLib.dll` 1.14.22 in `Libs/` (never commit it).
- The per-mod `Local.Build.props.example` files from before this layout still work for building a single mod, but `Environment.props` at the root is simpler.