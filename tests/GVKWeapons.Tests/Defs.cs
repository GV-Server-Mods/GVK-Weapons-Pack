using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Scripts;
using static Scripts.Structure;
using static Scripts.Structure.WeaponDefinition;

namespace GVKWeapons.Tests
{
    // The definitions the server compiles: CoreParts is linked into this project and built the way
    // CoreParts/script/PartCompile.cs builds it (GetBaseDefinitions -> new Parts().Container).
    internal static class Defs
    {
        static readonly Parts Parts = new Parts();

        public static WeaponDefinition[] Weapons => Parts.Container.WeaponDefs;

        public static WeaponDefinition ByMount(string subtypeId) =>
            Weapons.Single(w => w.Assignments.MountPoints.Any(m => m.SubtypeId == subtypeId));

        public static WeaponDefinition ByPartName(string partName) =>
            Weapons.Single(w => w.HardPoint.PartName == partName);

        // An ammo some weapon loads, by AmmoRound (several weapons share one ammo).
        public static AmmoDef Ammo(string ammoRound) =>
            Weapons.SelectMany(w => w.Ammos).First(a => a.AmmoRound == ammoRound);

        // An ammo property of Parts by its C# name, whether or not a weapon loads it.
        public static AmmoDef AmmoProperty(string name)
        {
            var p = typeof(Parts).GetProperty(name, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public)
                ?? throw new InvalidOperationException($"Parts has no ammo property {name}");
            return (AmmoDef)p.GetValue(Parts);
        }

        // Every ammo a weapon can put in the air: its Ammos list, plus fragments, followed by AmmoRound.
        public static List<AmmoDef> Flies(WeaponDefinition weapon)
        {
            var byRound = weapon.Ammos.GroupBy(a => a.AmmoRound).ToDictionary(g => g.Key, g => g.First());
            var result = new List<AmmoDef>();
            var queue = new Queue<AmmoDef>(weapon.Ammos.Where(a => a.HardPointUsable));
            while (queue.Count > 0)
            {
                var a = queue.Dequeue();
                if (result.Any(r => r.AmmoRound == a.AmmoRound)) continue;
                result.Add(a);
                if (a.Fragment.Fragments > 0 && !string.IsNullOrEmpty(a.Fragment.AmmoRound) && byRound.TryGetValue(a.Fragment.AmmoRound, out var frag))
                    queue.Enqueue(frag);
            }
            return result;
        }
    }
}
