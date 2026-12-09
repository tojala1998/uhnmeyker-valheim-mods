# Debug Fly Animation Toggle for Zen.ModLib

[Also published on Hexium](https://valheim.hexium.gg/mods/Uhnmeyker/DebugFlyAnimationToggle) · [Source on GitHub](https://github.com/tojala1998/uhnmeyker-valheim-mods/tree/main/DebugFlyAnimationToggle)

An **unofficial, independent** client-side compatibility addon by **Uhnmeyker**.

Restore Valheim's original debug-fly animation while keeping Zen.ModLib enabled, or switch back to Zen.ModLib's floating/falling pose at any time using the configuration toggle.

## Configuration

In BepInEx Configuration Manager (F1), open **Debug Fly Animation Toggle for Zen.ModLib** → **Animation**:

- `UseZenDebugFlyAnimation = false` (default): vanilla debug-fly pose.
- `UseZenDebugFlyAnimation = true`: Zen.ModLib's floating/falling pose.

Changes take effect while playing, without restarting. The config is saved in `BepInEx/config/Uhnmeyker.DebugFlyAnimationToggle.cfg`.

## Installation

Install with Gale or another compatible mod manager. **Zen.ModLib 1.14.22 is the tested dependency** and will be installed as a dependency by the mod manager. No server installation should be necessary for this local visual animation setting.

For manual installation, install Zen.ModLib and place `ZenDebugFlyToggle.dll` in `BepInEx/plugins/`.

## Compatibility

Verified in-game by the author with Zen.ModLib 1.14.22. This addon changes only the debug-fly animation Harmony patch; it does not modify Zen.ModLib on disk. Future Zen.ModLib updates could rename or remove that patch.

## Credits and disclaimer

Zen.ModLib is developed by **ZenDragon**. This addon is not affiliated with or endorsed by ZenDragon. No Zen.ModLib binaries, decompiled source, or art are bundled.

## License

The addon source code may be distributed under the MIT License by its author. The Zen.ModLib dependency remains the property of its respective rights holder and is **not** covered by this license. See `LICENSE`.

## Building from source

Requires the .NET SDK 8 and these reference DLLs, which are **not** included in this repository (they come from your own Valheim install and BepInEx 5):

- `BepInEx.dll`
- `0Harmony.dll`
- `assembly_valheim.dll`
- `UnityEngine.dll`
- `UnityEngine.CoreModule.dll`
- `UnityEngine.AnimationModule.dll`
- `Zen.ModLib.dll (version 1.14.22, from your mod manager's cache; never commit it)`

1. Copy `Local.Build.props.example` to `Local.Build.props` and set `LibsPath` to the folder holding those DLLs (or put them in a `lib\` folder next to the project file, or pass `-p:LibsPath=...` on the command line).
2. Run `dotnet build -c Release`.
3. The result is `bin\Release\netstandard2.1\ZenDebugFlyToggle.dll`. Install it under `BepInEx\plugins\<ModName>\`.

The `package\` folder holds the manifest, README, changelog and icon exactly as published on Hexium.