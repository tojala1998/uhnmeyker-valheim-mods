using UnityEngine;
namespace JotunnsFocus {
 public sealed class FocusMotion : MonoBehaviour {
  private Transform crystal; private Vector3 rest;
  private void Awake() { crystal = transform.Find("JotunnsFocus_Model/Crystal"); if(crystal) rest=crystal.localPosition; }
  private void Update() {
   if(SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null || !crystal) return;
   float t=Time.time;
   crystal.localPosition=rest + Vector3.up*(Mathf.Sin(t*0.8f)*0.015f);
   crystal.localRotation=Quaternion.Euler(0,t*8f,0);
  }
 }
}
