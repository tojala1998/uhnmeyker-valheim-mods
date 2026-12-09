using System;
using System.Collections.Generic;
using HarmonyLib;

namespace StairCorners
{
    internal static class MenuOrder
    {
        // Reorder only entries already present: unavailable recipes remain hidden.
        internal static void Reorder<T>(IList<T> pieces, Func<T,string> name)
        {
            foreach (var family in Plugin.Families)
            {
                string inner="staircorners_"+family.key+"_inner", outer="staircorners_"+family.key+"_outer";
                int anchor=-1;
                for (int i=0;i<pieces.Count;i++) if(name(pieces[i])==family.vanilla) {anchor=i;break;}
                if(anchor<0) continue;
                var pair=new List<T>();
                foreach(var id in new[]{inner,outer})
                    for(int i=0;i<pieces.Count;i++) if(name(pieces[i])==id) {pair.Add(pieces[i]);pieces.RemoveAt(i);break;}
                for(int i=0;i<pieces.Count;i++) if(name(pieces[i])==family.vanilla) {anchor=i;break;}
                foreach(var item in pair) pieces.Insert(++anchor,item);
            }
        }
        // Valheim 1.0's usage list reads a HashSet, so table ordering alone is insufficient.
        [HarmonyPatch(typeof(ByUsagePieceList),nameof(ByUsagePieceList.GetAvailablePiecesWithTag))]
        private static class Usage
        {
            [HarmonyPostfix, HarmonyPriority(Priority.Last)]
            private static void Postfix(IList<Piece> resultOut) => Reorder(resultOut,p=>p.gameObject.name);
        }
        [HarmonyPatch(typeof(ByMaterialPieceList),nameof(ByMaterialPieceList.GetAvailablePiecesWithTag))]
        private static class Material
        {
            [HarmonyPostfix, HarmonyPriority(Priority.Last)]
            private static void Postfix(IList<Piece> resultOut) => Reorder(resultOut,p=>p.gameObject.name);
        }
    }
}
