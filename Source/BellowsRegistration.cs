using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using UnityEngine;
using Object = UnityEngine.Object;

namespace JotunnsBellows
{
    internal static class BellowsRegistration
    {
        internal const string PrefabName = "JotunnsBellows_TB";
        private const string DonorPrefabName = "forge_ext1";
        private const string BlackForgePrefabName = "blackforge";
        private const string SmithsApronsPrefabName = "blackforge_ext5_apron";

        internal static GameObject Prefab;

        private static GameObject container;
        private static bool reportedReady;
        private static string lastMissing;
        private static readonly HashSet<PieceTable> tables = new HashSet<PieceTable>();

        internal static void CreateContainer(Transform parent)
        {
            container = new GameObject("JotunnsBellows_Prefabs");
            container.transform.SetParent(parent, false);
            container.SetActive(false); // Prevent donor Awake and network registration on templates.
        }

        internal static void Register(ZNetScene scene)
        {
            var existing = scene.m_prefabs.FirstOrDefault(p => p && p.name == PrefabName);
            if (existing) return;

            var donor = scene.m_prefabs.FirstOrDefault(p => p && p.name == DonorPrefabName);
            var forge = scene.m_prefabs.FirstOrDefault(p => p && p.name == BlackForgePrefabName);
            if (!donor || !forge || !forge.GetComponent<CraftingStation>())
                throw new InvalidOperationException("Missing vanilla forge_ext1 or blackforge prefab.");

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
                    throw new InvalidOperationException("Vanilla bellows lacks a required component.");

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
                colliderBody.center = new Vector3(0f, 0.47f, -0.02f);
                colliderBody.size = new Vector3(0.98f, 0.94f, 1.78f);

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
                extension.m_connectionOffset = new Vector3(0f, 0.68f, 0.85f);

                // Keep the donor's native connection effect and construction/damage sounds.
                clone.AddComponent<BellowsMotion>();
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

            var ids = new[] { "Gold", "MooseHide", "NornThread", "FrostCore" };
            var amounts = new[] { 2, 5, 5, 3 };
            var items = ids.Select(id => db.GetItemPrefab(id)?.GetComponent<ItemDrop>()).ToArray();
            var missing = string.Join(", ", ids.Where((id, i) => !items[i]));
            var piece = Prefab.GetComponent<Piece>();

            if (missing.Length != 0)
            {
                piece.m_enabled = false;
                if (lastMissing != missing)
                    Plugin.Log.LogWarning("Bellows recipe disabled: missing " + missing + ". Requires the Deep North items.");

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

            // Place bellows directly after Smith's Aprons in the Hammer's Crafting menu.
            // Fall back to the end if the vanilla entry is missing or renamed.
            if (!table.m_pieces.Contains(Prefab))
            {
                int apronIndex = table.m_pieces.FindIndex(
                    candidate => candidate && candidate.name == SmithsApronsPrefabName);

                if (apronIndex >= 0)
                {
                    table.m_pieces.Insert(apronIndex + 1, Prefab);
                    Plugin.Log.LogInfo("Jötunn's Bellows placed after Black Forge Smith's Aprons.");
                }
                else
                {
                    table.m_pieces.Add(Prefab);
                    Plugin.Log.LogWarning("Smith's Aprons not found; bellows appended to Crafting menu.");
                }
            }

            tables.Add(table);
            if (!reportedReady)
            {
                Plugin.Log.LogInfo("Bellows available in Hammer / Crafting: Gold:2, MooseHide:5, NornThread:5, FrostCore:3.");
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
                BellowsRegistration.Register(__instance);
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Bellows registration failed: " + e);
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
                BellowsRegistration.WireRecipe(db);
            }
            catch (Exception e)
            {
                Plugin.Log.LogError("Bellows recipe setup failed: " + e);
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
