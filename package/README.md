# Debug Fly Animation Toggle for Zen.ModLib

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
