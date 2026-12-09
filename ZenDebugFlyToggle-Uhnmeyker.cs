using System;
using System.Linq;
using System.Reflection;
using BepInEx;
using BepInEx.Configuration;
using HarmonyLib;

namespace ZenDebugFlyToggle
{
    [BepInPlugin("Uhnmeyker.DebugFlyAnimationToggle", "Debug Fly Animation Toggle for Zen.ModLib", "1.0.0")]
    [BepInDependency("ZenDragon.Zen.ModLib", BepInDependency.DependencyFlags.HardDependency)]
    public sealed class Plugin : BaseUnityPlugin
    {
        private const string PatchType = "Zen.FixVanilla.FixDebugFlyAnim";
        private const string PatchMethod = "Character_UpdateDebugFly";
        private Harmony harmony;
        private ConfigEntry<bool> useZenAnimation;
        private MethodBase original;
        private MethodInfo zenPostfix;

        private void Awake()
        {
            useZenAnimation = Config.Bind(
                "Animation", "UseZenDebugFlyAnimation", false,
                "True: use Zen.ModLib's falling/floating debug-fly animation. " +
                "False: restore the vanilla debug-fly animation. Changes apply in-game.");
            harmony = new Harmony("Uhnmeyker.DebugFlyAnimationToggle");
            useZenAnimation.SettingChanged += OnSettingChanged;
            LocatePatch();
            ApplySetting();
        }

        private void OnSettingChanged(object sender, EventArgs args) { ApplySetting(); }

        private void LocatePatch()
        {
            Type characterType = AccessTools.TypeByName("Character");
            Type patchType = AccessTools.TypeByName(PatchType);
            original = characterType == null ? null : AccessTools.Method(characterType, "UpdateDebugFly");
            zenPostfix = patchType == null ? null : AccessTools.Method(patchType, PatchMethod);
            if (original == null || zenPostfix == null)
                Logger.LogWarning("Zen debug-fly patch not found. Check Zen.ModLib version; no changes made.");
        }

        private bool HasZenPatch()
        {
            if (original == null || zenPostfix == null) return false;
            var info = Harmony.GetPatchInfo(original);
            return info != null && info.Postfixes.Any(p => p.PatchMethod == zenPostfix);
        }

        private void ApplySetting()
        {
            if (original == null || zenPostfix == null) return;
            if (!useZenAnimation.Value)
            {
                if (HasZenPatch())
                {
                    harmony.Unpatch(original, zenPostfix);
                    Logger.LogInfo("Disabled Zen.ModLib's debug-fly falling animation (vanilla animation restored).");
                }
            }
            else if (!HasZenPatch())
            {
                harmony.Patch(original, postfix: new HarmonyMethod(zenPostfix));
                Logger.LogInfo("Enabled Zen.ModLib's debug-fly falling animation.");
            }
        }

        private void OnDestroy()
        {
            if (useZenAnimation != null) useZenAnimation.SettingChanged -= OnSettingChanged;
        }
    }
}
