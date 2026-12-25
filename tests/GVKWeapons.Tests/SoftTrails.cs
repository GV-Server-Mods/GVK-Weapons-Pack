using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Xml.Linq;
using VRageMath;
using Xunit;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#921: trails fade in at the gun (Source/WeaponTrail/design.md). In game: runbook G50.
    // WeaponCore's side was read in RunAv.cs and Projectiles.cs, Workshop build 4da52ab.
    public class SoftTrails
    {
        const string Full = "WeaponTrail", Empty = "MD_TrailStart_Blank";

        static readonly string[][] Starts =
        {
            Enumerable.Range(0, 6).Select(i => "MD_TrailStart_" + i).ToArray(),
            new[] { "MD_TrailStart_Whole" },
            new[] { "MD_TrailStart_Half" },
        };

        // Every round of every gun that draws a trail: one entry per gun, since the NPC guns' rounds share names with the players'.
        static readonly List<(string Name, AmmoDef Ammo)> Rounds = Defs.Weapons
            .SelectMany(w => Defs.Flies(w).Select(a => ($"{w.HardPoint.PartName} / {a.AmmoRound}", a)))
            .Where(r => r.a.AmmoGraphics.Lines.Trail.Enable || Trails(r.a).Any()).ToList();

        static AmmoDef.GraphicDef.AdvBillboardsDef.Trail[] Trails(AmmoDef ammo) =>
            ammo.AmmoGraphics.AdvancedLines.AdvTrails ?? new AmmoDef.GraphicDef.AdvBillboardsDef.Trail[0];

        [Theory]
        [InlineData("Ballistics_HeavyCannon"), InlineData("Ballistics_HeavyCannon_Odin")]
        [InlineData("Missiles_Siege"), InlineData("Missiles_Siege_Fragment")]
        [InlineData("LargeCalibreAmmo"), InlineData("LargeCalibreAmmoHE"), InlineData("Ballistics_Cannon_NPC_Fragment1")]
        [InlineData("Lasers_Plasma")]
        [InlineData("SmallRailgunAmmo"), InlineData("SmallRailgunAmmo_NPC_Fragment1"), InlineData("HeavyRailgunAmmo")]
        [InlineData("FireworkRandom"), InlineData("FireworkRainbow"), InlineData("FireworkBlue"), InlineData("FireworkGreen")]
        [InlineData("FireworkRed"), InlineData("FireworkPink"), InlineData("FireworkYellow")]
        [InlineData("Griffin HE"), InlineData("Griffin HE Straight"), InlineData("Griffin HE Handheld")]
        [InlineData("Torpedo_Heavy"), InlineData("Missiles_Rocket")]
        public void The_trail_fades_in_once(string round)
        {
            var flown = Rounds.Where(r => r.Ammo.AmmoRound == round).ToList();
            Assert.NotEmpty(flown);
            foreach (var r in flown)
            {
                Assert.True(r.Ammo.AmmoGraphics.AdvancedLines.Enable, r.Name);
                foreach (var trail in Trails(r.Ammo))
                {
                    var shown = trail.Materials.SkipWhile(m => m == Empty).ToArray();
                    var start = shown.TakeWhile(m => m != Full).ToArray();
                    Assert.Contains(Starts, s => s.SequenceEqual(start));
                    Assert.All(shown.Skip(start.Length), m => Assert.Equal(Full, m));
                    var lasts = trail.Materials.Length * (trail.DelayBetweenSpawns + 1); // WeaponCore goes round the list
                    Assert.True(lasts > FlightTicks(r.Ammo), $"{r.Name}: the pictures last {lasts} ticks, the round {FlightTicks(r.Ammo)}");
                }
            }
        }

        // The bay's drones get theirs with their new model (hub GVK-Settings#906).
        [Fact]
        public void Only_beams_keep_the_standard_trail() =>
            Assert.All(Rounds.Where(r => r.Ammo.AmmoGraphics.Lines.Trail.Enable && r.Ammo.AmmoMagazine != "Others_Drone_Falcon"),
                r => Assert.True(r.Ammo.Beams.Enable, r.Name));

        [Fact]
        public void Every_trail_picture_exists()
        {
            var content = Path.Combine(Root(), "Content");
            var materials = XDocument.Load(Path.Combine(content, "Data", "TransparentMaterials.sbc")).Descendants("TransparentMaterial")
                .ToDictionary(m => (string)m.Element("Id").Element("SubtypeId"), m => (string)m.Element("Texture"));
            foreach (var name in Rounds.SelectMany(r => Trails(r.Ammo)).SelectMany(t => t.Materials).Distinct())
            {
                Assert.True(materials.ContainsKey(name), name);
                Assert.True(File.Exists(Path.Combine(content, materials[name].Replace('\\', Path.DirectorySeparatorChar))), materials[name]);
            }
        }

        [Fact]
        public void A_trail_shows_at_every_distance_and_widens_with_it()
        {
            foreach (var r in Rounds.Where(r => Trails(r.Ammo).Any()))
            {
                var trails = Trails(r.Ammo);
                Assert.True(trails.First().MinViewDistance == 0 && trails.Last().MaxViewDistance == 0, r.Name);
                foreach (var pair in trails.Zip(trails.Skip(1), (near, far) => (near, far)))
                {
                    Assert.True(pair.near.MaxViewDistance == pair.far.MinViewDistance, r.Name);
                    Assert.True(pair.near.Width < pair.far.Width, r.Name);
                }
            }
        }

        // The last piece runs to where the round would have been at the end of the tick it hit in.
        [Fact]
        public void A_trail_never_ends_far_behind_what_it_hit()
        {
            foreach (var r in Rounds)
                foreach (var trail in Trails(r.Ammo))
                    Assert.True(r.Ammo.Trajectory.DesiredSpeed / 60 - trail.P0.Z <= 25.5, r.Name);
        }

        // An NPC gun's round flies for two ticks, then a fragment carries on from where it was after the first.
        [Theory, InlineData("LargeCalibreAmmo", "Ballistics_Cannon_NPC_Fragment1"), InlineData("SmallRailgunAmmo", "SmallRailgunAmmo_NPC_Fragment1")]
        public void An_NPC_guns_trail_starts_once(string round, string fragment)
        {
            var parents = Rounds.Where(r => r.Ammo.AmmoRound == round && r.Ammo.Fragment.AmmoRound == fragment).ToList();
            Assert.NotEmpty(parents);
            foreach (var trail in parents.SelectMany(r => Trails(r.Ammo)))
                Assert.True(trail.Materials.TakeWhile(m => m == Empty).Count() * (trail.DelayBetweenSpawns + 1) >= 2);

            var speed = Defs.Ammo(fragment).Trajectory.DesiredSpeed / 60;
            foreach (var trail in Trails(Defs.Ammo(fragment)))
            {
                var every = (int)trail.DelayBetweenSpawns + 1;
                var piece = Array.FindIndex(trail.Materials, m => m != Empty);
                var begins = speed * (1 + Math.Max(0, piece * every - 1)) - trail.P0.Z; // it stands still on its first tick
                Assert.InRange(begins, 0, 30);
            }
        }

        // Longest it can fly: its range at its slowest, or its whole life when it speeds up or steers for real.
        static double FlightTicks(AmmoDef ammo)
        {
            var t = ammo.Trajectory;
            if (t.AccelPerSec > 0) return t.MaxLifeTime;
            var slowest = t.DesiredSpeed - Math.Max(t.SpeedVariance.Start, t.SpeedVariance.End);
            return Math.Min(t.MaxLifeTime, Math.Ceiling(t.MaxTrajectory / slowest * 60) + 1);
        }

        static string Root()
        {
            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (!File.Exists(Path.Combine(dir.FullName, "setk.ini"))) dir = dir.Parent;
            return dir.FullName;
        }
    }
}
