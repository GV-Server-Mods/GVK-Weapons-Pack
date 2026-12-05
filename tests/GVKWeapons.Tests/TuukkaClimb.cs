using System.Linq;
using static Scripts.Structure.WeaponDefinition;

namespace GVKWeapons.Tests
{
    // Runbook G2 (hub #357): the handheld Griffin fires "Griffin HE Handheld", a copy of the block Griffin HE that flies
    // the Tuukka's top-attack climb (DesiredElevation 500) with the weave of the owner's spec of 2026-11-13
    // (OffsetRatio 0.5, OffsetTime 30); the block Griffins keep their own flight. In game: the climb, weave and hit.
    public class TuukkaClimb
    {
        static bool Climbs(AmmoDef a) =>
            a.Trajectory.Approaches != null && a.Trajectory.Approaches.Any(s =>
                s.StartCondition1.ToString() == "DesiredElevation" && s.DesiredElevation == 500);

        [Fact]
        public void The_handheld_round_holds_the_climb_and_the_weave()
        {
            var round = Defs.Ammo("Griffin HE Handheld");
            Assert.True(Climbs(round), "Griffin HE Handheld has no DesiredElevation 500 climb");
            Assert.Equal(0.5f, round.Trajectory.Smarts.OffsetRatio);
            Assert.Equal(30, round.Trajectory.Smarts.OffsetTime);
            Assert.Equal(350, round.Trajectory.Smarts.OffsetMinRange);
        }

        [Fact]
        public void The_handheld_round_is_Griffin_HE_apart_from_its_flight()
        {
            // Owner's pick on hub #357 (2026-12-05): same item, damage, speed, range and look as the block Griffin.
            var round = Defs.Ammo("Griffin HE Handheld");
            var block = Defs.Ammo("Griffin HE");
            Assert.Equal(block.AmmoMagazine, round.AmmoMagazine);
            Assert.Equal(block.Health, round.Health);
            Assert.Equal(block.AreaOfDamage.EndOfLife.Damage, round.AreaOfDamage.EndOfLife.Damage);
            Assert.Equal(block.AreaOfDamage.EndOfLife.Radius, round.AreaOfDamage.EndOfLife.Radius);
            Assert.Equal(block.DamageScales.Grids.Small, round.DamageScales.Grids.Small);
            Assert.Equal(block.Trajectory.DesiredSpeed, round.Trajectory.DesiredSpeed);
            Assert.Equal(block.Trajectory.MaxTrajectory, round.Trajectory.MaxTrajectory);
            Assert.Equal(block.AmmoGraphics.ModelName, round.AmmoGraphics.ModelName);
            Assert.Equal(block.AmmoAudio.TravelSound, round.AmmoAudio.TravelSound);
        }

        [Fact]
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
