using BepInEx;
using HarmonyLib;

namespace CapeOfTheCallerFix
{
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    public sealed class Plugin : BaseUnityPlugin
    {
        public const string PluginGuid = "uhnmeyker.capeofthecallerfix";
        public const string PluginName = "Cape of the Caller Fix";
        public const string PluginVersion = "1.0.0";

        private Harmony harmony;

        private void Awake()
        {
            RecipePatch.Initialize(Logger);
            harmony = new Harmony(PluginGuid);
            harmony.PatchAll(typeof(RecipePatch));
            Logger.LogInfo("Cape of the Caller Fix loaded; waiting for ObjectDB recipes.");
        }

        private void OnDestroy()
        {
            if (harmony != null) harmony.UnpatchSelf();
        }
    }
}
