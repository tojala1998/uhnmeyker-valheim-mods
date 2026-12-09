using System;
using System.Collections.Generic;
using System.Linq;
namespace HarmonyLib { public class HarmonyPatch:Attribute { public HarmonyPatch(Type t,string s){} } public class HarmonyPostfix:Attribute{} public class HarmonyPriority:Attribute {public HarmonyPriority(int p){}} public static class Priority{ public const int Last=0;} }
public class Piece{public Piece gameObject=>this;public string name="";}
public class ByUsagePieceList {public void GetAvailablePiecesWithTag(){} }
public class ByMaterialPieceList {public void GetAvailablePiecesWithTag(){} }
namespace StairCorners {
 internal static class Plugin {internal class Family{public string key="",vanilla="";}internal static List<Family> Families=new(){new(){key="stone",vanilla="stone_stair"},new(){key="blackmarble",vanilla="blackmarble_stair"},new(){key="grausten",vanilla="piece_grausten_stonestair"}};}
 class Tests {
 static void Main(){var rng=new Random(42);int checks=0;
 foreach(var family in Plugin.Families) for(int count=0;count<100;count++) {
   var names=new List<string>{"other_a",family.vanilla,"other_b","staircorners_"+family.key+"_inner","staircorners_"+family.key+"_outer","other_c"};
   names=names.OrderBy(_=>rng.Next()).ToList();var others=names.Where(n=>!n.StartsWith("staircorners_")).ToArray();
   MenuOrder.Reorder(names,x=>x);int i=names.IndexOf(family.vanilla);
   if(names[i+1]!="staircorners_"+family.key+"_inner"||names[i+2]!="staircorners_"+family.key+"_outer")throw new Exception("Order");
   if(!others.SequenceEqual(names.Where(n=>!n.StartsWith("staircorners_"))))throw new Exception("Unrelated order");
   var again=names.ToArray();MenuOrder.Reorder(names,x=>x);if(!again.SequenceEqual(names))throw new Exception("Idempotence");checks++;
 }
 var hidden=new List<string>{"stone_stair","other","staircorners_stone_outer"};MenuOrder.Reorder(hidden,x=>x);if(hidden.Count!=3||hidden[1]!="staircorners_stone_outer")throw new Exception("Hidden piece");
 var missing=new List<string>{"other","staircorners_stone_inner"};MenuOrder.Reorder(missing,x=>x);if(missing[0]!="other")throw new Exception("Missing parent");
 Console.WriteLine($"PASS: {checks} shuffled menu cases; idempotence; unrelated order preserved; hidden pieces stay hidden; missing parents tolerated.");
 }
 }
}
