using HarmonyLib;

namespace StairCorners
{
    // Grausten inherits RandomMaterialValues. Player.SetupPlacementGhost removes
    // the preview's ZNetView before this component's deferred Start executes.
    // A preview needs no network-backed randomization; real pieces retain it.
    [HarmonyPatch(typeof(RandomMaterialValues), "Start")]
    internal static class PreviewMaterialGuard
    {
        private static bool Prefix(RandomMaterialValues __instance)
        {
            var go = __instance.gameObject;
            if (__instance.GetComponentInParent<ZNetView>() || !Player.IsPlacementGhost(go))
                return true;

            foreach (var family in Plugin.Families)
            {
                string prefix = "staircorners_" + family.key;
                if (go.name == prefix + "_inner" || go.name == prefix + "_outer")
                    return false;
            }
            return true;
        }
    }
}
