using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using UnityEngine;
using Object = UnityEngine.Object;

namespace JotunnsFocus
{
    internal static class FocusRegistration
    {
        internal const string PrefabName = "JotunnsFocus_TB";
        private const string DonorPrefabName = "piece_magetable_ext4";
        private const string GaldrTablePrefabName = "piece_magetable";
        private const string StandingLoomPrefabName = "piece_magetable_ext4";

        internal static GameObject Prefab;

        private static GameObject container;
        private static bool reportedReady;
        private static string lastMissing;
        private static readonly HashSet<PieceTable> tables = new HashSet<PieceTable>();

        internal static void CreateContainer(Transform parent)
        {
            container = new GameObject("JotunnsFocus_Prefabs");
            container.transform.SetParent(parent, false);
            container.SetActive(false); // Prevent donor Awake and network registration on templates.
        }

        internal static void Register(ZNetScene scene)
        {
            var existing = scene.m_prefabs.FirstOrDefault(p => p && p.name == PrefabName);
            if (existing) return;

            var donor = scene.m_prefabs.FirstOrDefault(p => p && p.name == DonorPrefabName);
            var forge = scene.m_prefabs.FirstOrDefault(p => p && p.name == GaldrTablePrefabName);
            if (!donor || !forge || !forge.GetComponent<CraftingStation>())
                throw new InvalidOperationException("Missing vanilla piece_magetable_ext4 or piece_magetable prefab.");

            // Rebuild for each ZNetScene; don't retain crafting station references across worlds.
            if (Prefab)
            {
                foreach (var table in tables)
                {
                    if (table) table.m_pieces.Remove(Prefab);
                }

                tables.Clear();
                Object.Destroy(Prefab);
                Prefab = null;
            }

            reportedReady = false;
            lastMissing = null;

            var clone = Object.Instantiate(donor, container.transform, false);
            clone.name = PrefabName;
            clone.SetActive(true); // Parent remains inactive; spawned copies can be active.

            try
            {
                var piece = clone.GetComponent<Piece>();
                var extension = clone.GetComponent<StationExtension>();
                var wear = clone.GetComponent<WearNTear>();
                if (!piece || !extension || !wear || !clone.GetComponent<ZNetView>())
                    throw new InvalidOperationException("Vanilla focus lacks a required component.");

                // Preserve the donor's shader before replacing its visual hierarchy.
                var shaderSource = donor.GetComponentsInChildren<MeshRenderer>(true)
                    .SelectMany(renderer => renderer.sharedMaterials)
                    .FirstOrDefault(material => material && material.HasProperty("_MainTex"));

                for (int i = clone.transform.childCount - 1; i >= 0; i--)
                    Object.DestroyImmediate(clone.transform.GetChild(i).gameObject);

                foreach (var collider in clone.GetComponents<Collider>())
                    Object.DestroyImmediate(collider);

                var visual = ModelAssets.Attach(clone.transform, shaderSource, clone.layer);
                var colliderBody = clone.AddComponent<BoxCollider>();
                colliderBody.center = new Vector3(0f, 0.68f, 0f);
                colliderBody.size = new Vector3(1.3f, 1.36f, 0.88f);
                var colliderFocus = clone.AddComponent<BoxCollider>();
                colliderFocus.center = new Vector3(0.12f, 1.82f, 0.08f);
                colliderFocus.size = new Vector3(0.66f, 1.06f, 0.44f);

                // The game may reference any of these damage-state objects.
                wear.m_new = visual;
                wear.m_worn = visual;
                wear.m_broken = visual;
                wear.m_wet = null;
                wear.m_snow = wear.m_snowWorn = wear.m_snowBroken = null;
                wear.m_fragmentRoots = new[] { visual };
                wear.m_nonSolidRenderers = new List<Renderer>();
                wear.m_autoCreateFragments = true;
                wear.m_health = 200f;

                piece.m_name = "$" + Texts.NameKey;
                piece.m_description = "$" + Texts.DescriptionKey;
                piece.m_category = Piece.PieceCategory.Crafting;
                piece.m_isUpgrade = true;
                piece.m_enabled = false; // Never expose a free recipe while ObjectDB loads.
                piece.m_icon = ModelAssets.Icon;
                piece.m_craftingStation = forge.GetComponent<CraftingStation>();
                piece.m_resources = Array.Empty<Piece.Requirement>();
                piece.m_canBeRemoved = true;
                piece.m_spaceRequirement = 0.65f;

                extension.m_craftingStation = piece.m_craftingStation;
                extension.m_maxStationDistance = 4f;
                extension.m_stack = false;
                extension.m_continousConnection = false;
                extension.m_connectionOffset = new Vector3(0f, 1.82f, 0f);

                // Keep the donor's native connection effect and construction/damage sounds.
                clone.AddComponent<FocusMotion>();
                Prefab = clone;
                scene.m_prefabs.Add(clone); // ZNetScene.Awake will build its name/hash lookup.

                Texts.Add(Localization.instance);
                Plugin.Log.LogInfo("Registered " + PrefabName + " with custom model and native StationExtension.");
            }
            catch
            {
                Object.Destroy(clone);
                throw;
            }
        }

        internal static void WireRecipe(ObjectDB db)
        {
            if (!db || !Prefab) return;

            var hammer = db.GetItemPrefab("Hammer");
            if (!hammer) return;

            var table = hammer.GetComponent<ItemDrop>()?.m_itemData.m_shared.m_buildPieces;
            if (!table) return;

            var ids = new[] { "Frostwood", "Gold", "FrostCore", "TrophyJotunWitch" };
            var amounts = new[] { 8, 5, 3, 1 };
            var items = ids.Select(id => db.GetItemPrefab(id)?.GetComponent<ItemDrop>()).ToArray();
            var missing = string.Join(", ", ids.Where((id, i) => !items[i]));
            var piece = Prefab.GetComponent<Piece>();

            if (missing.Length != 0)
            {
                piece.m_enabled = false;
                if (lastMissing != missing)
                    Plugin.Log.LogWarning("Focus recipe disabled: missing " + missing + ". Requires the Deep North items.");

                lastMissing = missing;
                return;
            }

            piece.m_resources = items.Select((item, i) => new Piece.Requirement
            {
                m_resItem = item,
                m_amount = amounts[i],
                m_amountPerLevel = 0,
                m_recover = true
            }).ToArray();
            piece.m_enabled = true;

            // Place focus directly after Standing Loom in the Hammer's Crafting menu.
            // Fall back to the end if the vanilla entry is missing or renamed.
            if (!table.m_pieces.Contains(Prefab))
            {
                int apronIndex = table.m_pieces.FindIndex(
                    candidate => candidate && candidate.name == StandingLoomPrefabName);

                if (apronIndex >= 0)
                {
                    table.m_pieces.Insert(apronIndex + 1, Prefab);
                    Plugin.Log.LogInfo("Jötunn's Focus placed after Standing Loom.");
                }
                else
                {
                    table.m_pieces.Add(Prefab);
                    Plugin.Log.LogWarning("Standing Loom not found; focus appended to Crafting menu.");
                }
            }

            tables.Add(table);
            if (!reportedReady)
            {
                Plugin.Log.LogInfo("Focus available in Hammer / Crafting: Frostwood:8, Gold:5, FrostCore:3, TrophyJotunWitch:1.");
                reportedReady = true;
            }
        }
    }

    [HarmonyPatch(typeof(ZNetScene), "Awake")]
    internal static class ScenePatch
    {
        [HarmonyPriority(Priority.Last)]
        private static void Prefix(ZNetScene __instance)
        {
            try
            {
                FocusRegistration.Register(__instance);
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Focus registration failed: " + e);
            }
        }

        private static void Postfix() => RecipePatch.SafeWire(ObjectDB.instance);
    }

    [HarmonyPatch(typeof(ObjectDB), "Awake")]
    internal static class RecipePatch
    {
        internal static void SafeWire(ObjectDB db)
        {
            try
            {
                FocusRegistration.WireRecipe(db);
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Focus recipe setup failed: " + e);
            }
        }

        [HarmonyPriority(Priority.Last)]
        private static void Postfix(ObjectDB __instance) => SafeWire(__instance);
    }

    [HarmonyPatch(typeof(ObjectDB), "CopyOtherDB")]
    internal static class CopyDatabasePatch
    {
        private static void Postfix(ObjectDB __instance) => RecipePatch.SafeWire(__instance);
    }
}
