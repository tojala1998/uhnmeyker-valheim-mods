using BepInEx;
using BepInEx.Logging;
using HarmonyLib;
using UnityEngine;

namespace JotunnsFocus
{
    [BepInPlugin(Guid, DisplayName, Version)]
    public sealed class Plugin : BaseUnityPlugin
    {
        public const string Guid = "tyler.jotunnsfocus";
        public const string DisplayName = "Jötunn's Focus";
        public const string Version = "1.0.0";
        internal static ManualLogSource Log;
        private Harmony harmony;
        private void Awake()
        {
            Log = Logger;
            FocusRegistration.CreateContainer(transform);
            harmony = new Harmony(Guid);
            harmony.PatchAll(typeof(Plugin).Assembly);
            Logger.LogInfo(DisplayName + " " + Version + " loaded; awaiting game prefabs.");
        }
        private void OnDestroy()
        {
            harmony?.UnpatchSelf();
        }
    }

    internal static class Texts
    {
        internal const string NameKey = "piece_jotunnsfocus";
        internal const string DescriptionKey = "piece_jotunnsfocus_description";
        internal const string Description = "Galdr Table improvement – This crystal draws magic into a fine point. The rest requires a steady hand.";
        internal static void Add(Localization localization)
        {
            if (localization == null) return;
            // AddWord is private in the shipped game, even when reference DLLs are publicized.
            var addWord = AccessTools.Method(typeof(Localization), "AddWord", new[] { typeof(string), typeof(string) });
            addWord.Invoke(localization, new object[] { NameKey, Plugin.DisplayName });
            addWord.Invoke(localization, new object[] { DescriptionKey, Description });
        }
    }

    [HarmonyPatch(typeof(Localization), "SetupLanguage")]
    internal static class LanguagePatch
    {
        private static void Postfix(Localization __instance) => Texts.Add(__instance);
    }
}
