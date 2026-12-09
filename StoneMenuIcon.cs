using Jotunn.Managers;
using UnityEngine;
using Object = UnityEngine.Object;

namespace StairCorners
{
    internal static class StoneMenuIcon
    {
        internal static Sprite Render(Mesh sourceMesh, Material sourceMaterial)
        {
            var target = new GameObject("StairCorners_StoneIcon");
            target.SetActive(false);
            var mesh = Object.Instantiate(sourceMesh);
            var material = new Material(sourceMaterial);
            try
            {
                // The small menu image benefits from crisp faces instead of the
                // deliberately smoothed normals used by the actual building mesh.
                mesh.RecalculateNormals();
                mesh.RecalculateTangents();
                if (material.HasProperty("_BumpScale")) material.SetFloat("_BumpScale", 0f);
                if (material.HasProperty("_Glossiness")) material.SetFloat("_Glossiness", 0f);
                if (material.HasProperty("_ValueNoise")) material.SetFloat("_ValueNoise", 0f);
                if (material.HasProperty("_AddRain")) material.SetFloat("_AddRain", 0f);
                target.AddComponent<MeshFilter>().sharedMesh = mesh;
                target.AddComponent<MeshRenderer>().sharedMaterial = material;
                target.SetActive(true);
                return RenderManager.Instance.Render(new RenderManager.RenderRequest(target)
                {
                    Width = 256,
                    Height = 256,
                    Rotation = Quaternion.Euler(30f, -45f, 0f),
                    ParticleSimulationTime = -1f,
                    UseCache = false
                });
            }
            finally
            {
                Object.Destroy(target);
                // RenderManager also schedules its render clone for destruction.
                Object.Destroy(mesh);
                Object.Destroy(material);
            }
        }
    }
}
