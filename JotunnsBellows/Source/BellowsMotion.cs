using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using UnityEngine;

namespace JotunnsBellows
{
    public sealed class BellowsMotion : MonoBehaviour
    {
        private const string RpcName = "JB_Pump";
        private sealed class MovingPart
        {
            internal Mesh Mesh;
            internal Vector3[] Rest, Current;
            internal float[] Weights;
        }
        private readonly List<MovingPart> parts = new List<MovingPart>();
        private ZNetView view;
        private float activeUntil, nextBroadcast, blend;
        private bool wasMoving;
        private void Awake()
        {
            view = GetComponent<ZNetView>();
            if (!view || view.GetZDO() == null) return; // Placement ghosts remain still.
            view.Register(RpcName, (long sender) => activeUntil = Time.time + 2.5f);
            if (SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null) return;
            foreach (var filter in GetComponentsInChildren<MeshFilter>(true))
            {
                if (!filter.sharedMesh || !ModelAssets.Parts.TryGetValue(filter.sharedMesh.name, out var source)
                    || !source.Weights.Any(w => w > 0)) continue;
                var mesh = Instantiate(source.Mesh);
                mesh.MarkDynamic();
                filter.sharedMesh = mesh;
                parts.Add(new MovingPart { Mesh = mesh, Rest = source.Mesh.vertices, Current = source.Mesh.vertices, Weights = source.Weights });
            }
        }
        internal void Poke()
        {
            if (!view || view.GetZDO() == null) return;
            activeUntil = Time.time + 2.5f;
            if (Time.time < nextBroadcast) return;
            nextBroadcast = Time.time + 1f;
            view.InvokeRPC(ZNetView.Everybody, RpcName);
        }
        private void Update()
        {
            if (parts.Count == 0) return;
            blend = Mathf.MoveTowards(blend, Time.time < activeUntil ? 1f : 0f, Time.deltaTime * 2f);
            if (blend == 0 && !wasMoving) return;
            wasMoving = blend > 0;
            float compression = blend * 0.11f * (0.5f - 0.5f * Mathf.Cos(Time.time * 2.8f));
            foreach (var part in parts)
            {
                for (int i = 0; i < part.Current.Length; i++)
                    part.Current[i] = part.Rest[i] - Vector3.up * (compression * part.Weights[i]);
                part.Mesh.vertices = part.Current;
                part.Mesh.RecalculateNormals();
                part.Mesh.RecalculateBounds();
            }
        }
        private void OnDestroy()
        {
            foreach (var part in parts) if (part.Mesh) Destroy(part.Mesh);
        }
    }
    [HarmonyPatch(typeof(StationExtension), "PokeEffect")]
    internal static class PumpPatch
    {
        private static void Postfix(StationExtension __instance) => __instance.GetComponent<BellowsMotion>()?.Poke();
    }
}
