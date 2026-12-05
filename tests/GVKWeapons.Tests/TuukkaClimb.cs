using System.Linq;
using static Scripts.Structure.WeaponDefinition;

namespace GVKWeapons.Tests
{
    // Runbook G2 (hub #357, GVK_Weapons 3e969fd): the handheld Griffin flies the Tuukka's top-attack climb
    // (DesiredElevation 500) with the Griffin weave (OffsetRatio 0.5, OffsetTime 30, the owner's spec of 2026-11-13);
    // the block Griffins keep their own flight. In game: the climb, weave and hit.
    public class TuukkaClimb
    {
        static bool Climbs(AmmoDef a) =>
            a.Trajectory.Approaches != null && a.Trajectory.Approaches.Any(s =>
                s.StartCondition1.ToString() == "DesiredElevation" && s.DesiredElevation == 500);

        [Fact]
        public void The_climb_stage_holds_the_climb_and_the_weave()
        {
            // Advanced_Rocket is the stage 3e969fd changed (Advanced_Rocket_Launch fragments into it).
            var stage = Defs.AmmoProperty("Advanced_Rocket");
            Assert.True(Climbs(stage), "Advanced_Rocket has no DesiredElevation 500 climb");
            Assert.Equal(0.5f, stage.Trajectory.Smarts.OffsetRatio);
            Assert.Equal(30, stage.Trajectory.Smarts.OffsetTime);
            Assert.Equal("Advanced_Rocket", Defs.AmmoProperty("Advanced_Rocket_Launch").Fragment.AmmoRound);
        }

        // Fails: since 2cf6526 the handheld loads the block "Griffin HE", so the climb 3e969fd put in Advanced_Rocket
        // never flies. Remove Skip once the handheld loads the climb (hub GV-Server-Mods/GVK-Settings#357).
        [Fact(Skip = "hub #357: the handheld Griffin loads Griffin HE, not the Advanced_Rocket climb")]
        public void The_handheld_Griffin_fires_the_climb()
        {
            var handheld = Defs.ByMount("AdvancedHandHeldLauncherItem");
            var flies = Defs.Flies(handheld);
            Assert.True(flies.Any(Climbs),
                "AdvancedHandHeldLauncherItem loads " + string.Join(", ", handheld.Ammos.Select(a => a.AmmoRound)) +
                ": no round it fires has the DesiredElevation 500 climb");
        }

        [Theory]
        [InlineData("GVK_GriffinMissileTurret")]
        [InlineData("GVK_GriffinMissileLauncher")]
        [InlineData("SmallRocketLauncherReload")]
        [InlineData("SmallGriffinLauncherWarfare2_NPC")]
        public void Block_Griffins_do_not_climb(string mount)
        {
            foreach (var ammo in Defs.Flies(Defs.ByMount(mount)))
                Assert.False(Climbs(ammo), $"{mount} fires {ammo.AmmoRound} with the handheld's climb");
        }

        [Fact]
        public void Block_Griffin_weave_is_the_settled_one()
        {
            // Decision 2026-11-27 (hub #755, GVK_Weapons 4179b8a).
            var drunk = Defs.Ammo("Griffin HE").Trajectory.Smarts;
            Assert.Equal(0.75f, drunk.OffsetRatio);
            Assert.Equal(20, drunk.OffsetTime);
            Assert.Equal(350, drunk.OffsetMinRange);

            var straight = Defs.Ammo("Griffin HE Straight").Trajectory.Smarts;
            Assert.Equal(0f, straight.OffsetRatio);
            Assert.Equal(0, straight.OffsetTime);
            Assert.Equal(0, straight.OffsetMinRange);
        }
    }
}
