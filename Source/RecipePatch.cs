using System;
using BepInEx.Logging;
using HarmonyLib;

namespace CapeOfTheCallerFix
{
    [HarmonyPatch]
    internal static class RecipePatch
    {
        private const string CapePrefabName = "CapeDeepNorthMage";
        private const int VanillaLevel = 4;
        private const int FixedLevel = 3;
        private static ManualLogSource logger;
        private static bool reportedSuccess;
        private static bool reportedOtherLevel;

        internal static void Initialize(ManualLogSource log) { logger = log; }

        [HarmonyPostfix]
        [HarmonyPatch(typeof(ObjectDB), nameof(ObjectDB.Awake))]
        private static void ObjectDBAwakePostfix(ObjectDB __instance) { Apply(__instance); }

        [HarmonyPostfix]
        [HarmonyPatch(typeof(ObjectDB), nameof(ObjectDB.CopyOtherDB))]
        private static void ObjectDBCopyPostfix(ObjectDB __instance) { Apply(__instance); }

        private static void Apply(ObjectDB db)
        {
            if (db == null || db.m_recipes == null) return;

            foreach (var recipe in db.m_recipes)
            {
                if (recipe == null || recipe.m_item == null || recipe.m_item.gameObject == null) continue;
                string name = recipe.m_item.gameObject.name;
                if (!string.Equals(name, CapePrefabName, StringComparison.Ordinal) &&
                    !string.Equals(name, CapePrefabName + "(Clone)", StringComparison.Ordinal)) continue;

                if (recipe.m_minStationLevel == FixedLevel) return;
                if (recipe.m_minStationLevel != VanillaLevel)
                {
                    if (!reportedOtherLevel)
                    {
                        reportedOtherLevel = true;
                        logger?.LogWarning("Cape recipe's base station level is " + recipe.m_minStationLevel +
                                           "; expected 4. Leaving it unchanged for compatibility.");
                    }
                    return;
                }

                recipe.m_minStationLevel = FixedLevel;
                if (!reportedSuccess)
                {
                    reportedSuccess = true;
                    logger?.LogInfo("Cape of the Caller Galdr Table requirement changed 4 -> 3 (Q1/Q2/Q3/Q4: 3/4/5/6).");
                }
                return;
            }
        }
    }
}
