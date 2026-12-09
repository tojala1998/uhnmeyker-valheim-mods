using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;

namespace JotunnsFocus
{
    internal sealed class ModelPart
    {
        internal string Name;
        internal int Material;
        internal Mesh Mesh;
        internal float[] Weights;
    }
    internal static class ModelAssets
    {
        internal static readonly Dictionary<string, ModelPart> Parts = new Dictionary<string, ModelPart>();
        private static readonly List<Material> materials = new List<Material>();
        internal static Sprite Icon;
        private static Stream Open(string name) => Assembly.GetExecutingAssembly().GetManifestResourceStream("JotunnsFocus." + name)
            ?? throw new InvalidDataException("Missing embedded asset: " + name);
        internal static GameObject Attach(Transform parent, Material source, int layer)
        {
            if (Parts.Count == 0) Load(source);
            var root = new GameObject("JotunnsFocus_Model");
            root.layer = layer;
            root.transform.SetParent(parent, false);
            foreach (var part in Parts.Values)
            {
                var obj = new GameObject(part.Name);
                obj.layer = layer;
                obj.transform.SetParent(root.transform, false);
                if (part.Name == "Crystal") obj.transform.localPosition = new Vector3(0, 1.82f, 0);
                obj.AddComponent<MeshFilter>().sharedMesh = part.Mesh;
                obj.AddComponent<MeshRenderer>().sharedMaterial = materials[part.Material];
            }
            if (SystemInfo.graphicsDeviceType != UnityEngine.Rendering.GraphicsDeviceType.Null)
            {
                var glow = new GameObject("Crystal_Worklight");
                glow.transform.SetParent(root.transform, false);
                glow.transform.localPosition = new Vector3(0, 1.62f, 0);
                var light = glow.AddComponent<Light>();
                light.type = LightType.Point;
                light.color = new Color(0.32f, 0.68f, 1f);
                light.intensity = 0.4f;
                light.range = 1.1f;
                light.shadows = LightShadows.None;
            }
            return root;
        }
        private static Texture2D ReadTexture(BinaryReader reader, int width, int height)
        {
            var texture = new Texture2D(width, height, TextureFormat.RGBA32, false);
            texture.filterMode = FilterMode.Point;
            texture.wrapMode = TextureWrapMode.Repeat;
            var bytes = reader.ReadBytes(width * height * 4);
            if (bytes.Length != width * height * 4) throw new EndOfStreamException();
            texture.LoadRawTextureData(bytes);
            texture.Apply(false, true);
            return texture;
        }
        private static void Load(Material source)
        {
            using (var reader = new BinaryReader(Open("focus.jbm")))
            {
                if (reader.ReadInt32() != 0x314d424a) throw new InvalidDataException("Unsupported focus model.");
                int count = reader.ReadInt32();
                for (int i = 0; i < count; i++)
                {
                    string name = reader.ReadString();
                    float metallic = reader.ReadSingle(), gloss = reader.ReadSingle(), glow = reader.ReadSingle();
                    int size = reader.ReadInt32();
                    var texture = ReadTexture(reader, size, size);
                    var mat = source ? new Material(source) : new Material(Shader.Find("Standard"));
                    mat.name = "JF_" + name;
                    if (mat.HasProperty("_MainTex")) { mat.SetTexture("_MainTex", texture); mat.SetTextureScale("_MainTex", Vector2.one); mat.SetTextureOffset("_MainTex", Vector2.zero); }
                    if (mat.HasProperty("_Color")) mat.SetColor("_Color", Color.white);
                    foreach (var property in new[] { "_BumpMap", "_MetallicGlossMap", "_OcclusionMap" })
                        if (mat.HasProperty(property)) mat.SetTexture(property, null);
                    mat.DisableKeyword("_NORMALMAP"); mat.DisableKeyword("_METALLICGLOSSMAP");
                    if (mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic", metallic);
                    if (mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness", gloss);
                    if (mat.HasProperty("_EmissionColor")) mat.SetColor("_EmissionColor", new Color(0.15f, 0.6f, 0.85f) * glow);
                    if (mat.HasProperty("_EmissionMap")) mat.SetTexture("_EmissionMap", texture);
                    if (glow > 0) mat.EnableKeyword("_EMISSION"); else mat.DisableKeyword("_EMISSION");
                    materials.Add(mat);
                }
                int partCount = reader.ReadInt32();
                for (int i = 0; i < partCount; i++)
                {
                    var part = new ModelPart { Name = reader.ReadString(), Material = reader.ReadInt32() };
                    int vertices = reader.ReadInt32(), triangles = reader.ReadInt32();
                    var positions = new Vector3[vertices]; var normals = new Vector3[vertices];
                    var uv = new Vector2[vertices]; part.Weights = new float[vertices];
                    for (int v = 0; v < vertices; v++)
                    {
                        positions[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        normals[v] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        uv[v] = new Vector2(reader.ReadSingle(), reader.ReadSingle());
                        part.Weights[v] = reader.ReadSingle();
                    }
                    var indices = new int[triangles * 3];
                    for (int t = 0; t < indices.Length; t++) indices[t] = reader.ReadInt32();
                    part.Mesh = new Mesh { name = part.Name, vertices = positions, normals = normals, uv = uv, triangles = indices };
                    part.Mesh.RecalculateBounds();
                    Parts.Add(part.Name, part);
                }
            }
            using (var reader = new BinaryReader(Open("icon.rgba")))
            {
                var texture = ReadTexture(reader, 128, 128);
                Icon = Sprite.Create(texture, new Rect(0, 0, 128, 128), new Vector2(0.5f, 0.5f), 100);
            }
        }
    }
}
