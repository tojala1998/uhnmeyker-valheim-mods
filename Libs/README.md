# Libs

Reference DLLs for compiling the mods. **They are not committed** (the folder's contents are gitignored); copy them in from your own installs:

From `Valheim\valheim_Data\Managed\`:

- `assembly_valheim.dll` (**CapeOfTheCallerFix needs a publicized copy**; the other mods build against the stock DLL)
- `assembly_utils.dll`, `assembly_guiutils.dll`, `gui_framework.dll`, `SoftReferenceableAssets.dll`, `Splatform.dll`
- `Unity.InputSystem.dll`, `Unity.TextMeshPro.dll`
- `UnityEngine.dll`, `UnityEngine.CoreModule.dll`, `UnityEngine.AnimationModule.dll`, `UnityEngine.IMGUIModule.dll`, `UnityEngine.InputLegacyModule.dll`, `UnityEngine.PhysicsModule.dll`, `UnityEngine.UI.dll`, `UnityEngine.UIModule.dll`
- `netstandard.dll`

From `Valheim\BepInEx\core\` (BepInExPack Valheim 5):

- `BepInEx.dll`, `0Harmony.dll`, `BepInEx.Harmony.dll`

From your mod manager's cache:

- `Zen.ModLib.dll` version 1.14.22 (only DebugFlyAnimationToggle needs it)

To keep them somewhere else, set `LibsPath` in `Environment.props` (see `Environment.props.example`).