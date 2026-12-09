using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BepInEx;
using HarmonyLib;
using Jotunn.Entities;
using Jotunn.Managers;
using Jotunn.Utils;
using Newtonsoft.Json;
using UnityEngine;
using Object = UnityEngine.Object;

namespace StairCorners
{
    [BepInPlugin(Guid, "Stair Corners", Version)]
    [BepInDependency(Jotunn.Main.ModGuid, "2.30.2")]
    [NetworkCompatibility(CompatibilityLevel.EveryoneMustHaveMod, VersionStrictness.Patch)]
    public sealed class Plugin : BaseUnityPlugin
    {
        public const string Guid = "com.tyler.staircorners";
        public const string Version = "1.0.0";
        internal static readonly List<Family> Families = new List<Family>();
        private Harmony harmony;
        private bool initialized;

        internal sealed class Family
        {
            public string key = "", material = "", vanilla = "";
            public int cost = 6;
            [JsonIgnore] public GameObject Inner, Outer;
        }

        private void Awake()
        {
            Families.Clear();
            using (var reader = new StreamReader(MeshAssets.Resource("pieces.json")))
                Families.AddRange(JsonConvert.DeserializeObject<Family[]>(reader.ReadToEnd()));
            harmony = new Harmony(Guid);
            harmony.PatchAll();
            PrefabManager.OnVanillaPrefabsAvailable += CreatePieces;
            PieceManager.OnPiecesRegistered += OrderHammer;
        }

        private void CreatePieces()
        {
            if (initialized) return;
            var created = new List<GameObject>();
            try
            {
                var outer = MeshAssets.Load("outer"); var inner = MeshAssets.Load("inner");
                var marbleInner = MeshAssets.Load("inner-blackmarble");
                var outerCollider = MeshAssets.Load("outer-collider");
                var ramps = new[] { MeshAssets.Ramp(false), MeshAssets.Ramp(true) };
                // Validate every parent before registering anything; missing game prefabs
                // must produce a clear failure instead of a silent partial installation.
                var parents = Families.Select(f => PrefabManager.Instance.GetPrefab(f.vanilla)
                    ?? throw new InvalidOperationException("Vanilla stair unavailable: " + f.vanilla)).ToArray();
                for (int i = 0; i < Families.Count; ++i)
                {
                    var f = Families[i];
                    f.Inner = Create(f, parents[i], true, f.key == "blackmarble" ? marbleInner : inner, ramps, created);
                    f.Outer = Create(f, parents[i], false, outer, new[] { outerCollider }, created);
                }
                foreach (var go in created)
                    if (!PieceManager.Instance.AddPiece(new CustomPiece(go, "Hammer", false) { Usage = new[] { "Building", "Stairs" } }))
                        throw new InvalidOperationException("Could not register " + go.name);
                initialized = true;
                PrefabManager.OnVanillaPrefabsAvailable -= CreatePieces;
                Logger.LogInfo("Registered exactly six Stair Corners pieces (1.0.0).");
            }
            catch (Exception ex)
            {
                foreach (var go in created)
                {
                    PieceManager.Instance.RemovePiece(go.name);
                    PrefabManager.Instance.RemovePrefab(go.name);
                    Object.Destroy(go);
                }
                Logger.LogError("Stair Corners initialization failed: " + ex);
                // A failed content install is unsafe to use for an existing world.
                PrefabManager.OnVanillaPrefabsAvailable -= CreatePieces;
            }
        }

        private GameObject Create(Family family, GameObject parent, bool inner, Mesh mesh, Mesh[] colliders, List<GameObject> created)
        {
            string shape = inner ? "inner" : "outer";
            string id = "staircorners_" + family.key + "_" + shape;
            var baseWear = parent.GetComponent<WearNTear>();
            var newMaterial = MaterialOf(baseWear.m_new);
            var wornMaterial = MaterialOf(baseWear.m_worn);
            var brokenMaterial = MaterialOf(baseWear.m_broken);
            var go = PrefabManager.Instance.CreateClonedPrefab(id, parent);
            if (!go) throw new InvalidOperationException("Could not clone " + id);
            created.Add(go);
            // Jotunn's inactive prefab container prevents Awake until a real instance exists.
            var children = new List<GameObject>();
            foreach (Transform child in go.transform) children.Add(child.gameObject);
            foreach (var child in children) Object.DestroyImmediate(child);
            go.transform.localPosition = Vector3.zero;
            go.transform.localRotation = Quaternion.identity;
            go.transform.localScale = Vector3.one;
            var piece = go.GetComponent<Piece>();
            var wear = go.GetComponent<WearNTear>();
            string token = "piece_" + id;
            LocalizationManager.Instance.GetLocalization().AddTranslation("English", token,
                family.material + " Stair " + (inner ? "Inner" : "Outer") + " Corner");
            piece.m_name = "$" + token;
            piece.m_description = "";
            piece.m_resources = parent.GetComponent<Piece>().m_resources.Select(r => new Piece.Requirement {
                m_resItem=r.m_resItem, m_amount=family.cost, m_amountPerLevel=0, m_recover=true
            }).ToArray();
            wear.m_new = Visual(go, "New", mesh, newMaterial);
            wear.m_worn = Visual(go, "Worn", mesh, wornMaterial);
            wear.m_broken = Visual(go, "Broken", mesh, brokenMaterial);
            wear.m_worn.SetActive(false); wear.m_broken.SetActive(false);
            // The vanilla snow shell has a straight stair silhouette and cannot fit a corner.
            wear.m_snow = null; wear.m_snowWorn = null; wear.m_snowBroken = null;
            wear.m_wet = null;
            wear.m_nonSolidRenderers = new List<Renderer>();
            wear.m_fragmentRoots = new[] { wear.m_new, wear.m_worn, wear.m_broken };
            foreach (var colliderMesh in colliders)
            {
                var child = Child(go, "collider");
                var collider = child.AddComponent<MeshCollider>();
                collider.sharedMesh = colliderMesh; collider.convex = true;
            }
            // Preserve the source outer corner's five anchors; inner adds the other two
            // high corners where it joins straight stairs and upper floors.
            foreach (var x in new[] {-1f,1f}) foreach (var z in new[] {-1f,1f})
                Snap(go, new Vector3(x,0,z), "$hud_snappoint_bottom");
            Snap(go, new Vector3(-1,1,-1), "$hud_snappoint_top");
            if (inner)
            {
                Snap(go, new Vector3(1,1,-1), "$hud_snappoint_top 2");
                Snap(go, new Vector3(-1,1,1), "$hud_snappoint_top 3");
            }
            // Clients render distinct icons from the final material and geometry. Dedicated
            // servers keep the inherited icon and require no graphics device.
            if (SystemInfo.graphicsDeviceType != UnityEngine.Rendering.GraphicsDeviceType.Null)
            {
                var icon = family.key == "stone"
                    ? StoneMenuIcon.Render(mesh, newMaterial)
                    : RenderManager.Instance.Render(go, RenderManager.IsometricRotation);
                if (icon) piece.m_icon = icon;
                else Logger.LogWarning("Icon render failed; using vanilla stair icon for " + id);
            }
            Logger.LogInfo(id + ": cost=" + family.cost + ", health=" + wear.m_health
                + ", support=" + wear.m_materialType + ", snaps=" + (inner ? 7 : 5));
            return go;
        }

        private static Material MaterialOf(GameObject state)
        {
            var renderer = state ? state.GetComponentInChildren<MeshRenderer>(true) : null;
            if (!renderer || !renderer.sharedMaterial) throw new InvalidOperationException("Missing vanilla stair material");
            return renderer.sharedMaterial;
        }
        private static GameObject Child(GameObject root, string name)
        {
            var go = new GameObject(name) { layer = root.layer };
            go.transform.SetParent(root.transform, false); return go;
        }
        private static GameObject Visual(GameObject root, string name, Mesh mesh, Material material)
        {
            var go = Child(root,name);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = material;
            return go;
        }
        private static void Snap(GameObject root, Vector3 point, string name)
        {
            var go = Child(root,name); go.tag = "snappoint"; go.transform.localPosition = point;
        }
        private static void OrderHammer()
        {
            var table = PieceManager.Instance.GetPieceTable("Hammer");
            if (!table) return;
            MenuOrder.Reorder(table.m_pieces, go => go.name);
        }
        private void OnDestroy()
        {
            PrefabManager.OnVanillaPrefabsAvailable -= CreatePieces;
            PieceManager.OnPiecesRegistered -= OrderHammer;
            harmony?.UnpatchSelf();
        }
    }
}

