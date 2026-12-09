using System;
using System.IO;
using System.Reflection;
using UnityEngine;

namespace StairCorners
{
    internal static class MeshAssets
    {
        internal static Stream Resource(string name) => Assembly.GetExecutingAssembly()
            .GetManifestResourceStream("StairCorners.Assets." + name)
            ?? throw new InvalidDataException("Missing embedded resource: " + name);

        internal static Mesh Load(string name)
        {
            using (var r = new BinaryReader(Resource(name + ".meshbin")))
            {
                int count = r.ReadInt32(), indexCount = r.ReadInt32();
                var vertices = new Vector3[count]; var normals = new Vector3[count];
                var uv = new Vector2[count]; var triangles = new int[indexCount];
                for (int i = 0; i < count; ++i)
                {
                    vertices[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    normals[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
                }
                for (int i = 0; i < indexCount; ++i) triangles[i] = r.ReadInt32();
                var mesh = new Mesh { name = "StairCorners_" + name, vertices = vertices, normals = normals, uv = uv, triangles = triangles };
                mesh.RecalculateBounds(); mesh.RecalculateTangents();
                return mesh;
            }
        }

        // Two overlapping convex ramps form max(height(x), height(z)). A single convex
        // hull would fill the low inner corner and make characters float above it.
        internal static Mesh Ramp(bool turn)
        {
            var v = new[] { new Vector3(-1,0,-1),new Vector3(1,0,-1),new Vector3(-1,0,1),new Vector3(1,0,1),new Vector3(-1,1,-1),new Vector3(1,1,-1) };
            if (turn) for (int i=0;i<v.Length;i++) v[i] = new Vector3(v[i].z,v[i].y,v[i].x);
            var t = new[] {0,1,2, 1,3,2, 0,4,1, 1,4,5, 0,2,4, 1,5,3, 2,3,4, 3,5,4};
            if (turn) for (int i=0;i<t.Length;i+=3) { int a=t[i];t[i]=t[i+2];t[i+2]=a; }
            var mesh = new Mesh { name = "StairCorners_inner_ramp", vertices = v, triangles = t };
            mesh.RecalculateNormals(); mesh.RecalculateBounds(); return mesh;
        }
    }
}
