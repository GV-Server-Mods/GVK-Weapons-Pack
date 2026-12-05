using System.Linq;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;

namespace GVKWeapons.Tests
{
    // Runbook G2 (hub #357): the handheld Griffin fires "Griffin HE Handheld", a copy of the block Griffin HE that flies
    // the Tuukka's top-attack climb with the weave of the owner's spec of 2026-11-13 (OffsetRatio 0.5, OffsetTime 30);
    // the block Griffins keep their own flight. After the first in-game test (2026-12-05) the owner halved the climb
    // to 250 m and asked for no spread. The second test overshot: the stage held on to 230 m out, too close to turn
    // down from 250 m at 450 m/s, so the dive now starts about 600 m out. In game: the climb, weave and hit.
    public class TuukkaClimb
    {
        static ApproachDef? Climb(AmmoDef a) =>
            a.Trajectory.Approaches?.Where(s => s.StartCondition1.ToString() == "DesiredElevation" && s.DesiredElevation > 0)
                .Select(s => (ApproachDef?)s).FirstOrDefault();

        static bool Climbs(AmmoDef a) => Climb(a) != null;

        static ApproachDef HandheldClimb(AmmoDef round) =>
            Climb(round) ?? throw new Xunit.Sdk.XunitException(round.AmmoRound + " has no DesiredElevation climb");

        // WeaponCore AmmoConstants.CollisionShape: a line's size is its Diameter, a sphere's half of it, 1 when unset.
        static double CollisionSize(AmmoDef a) =>
            a.Shape.Diameter <= 0 ? 1 : a.Shape.Shape.ToString() == "LineShape" ? a.Shape.Diameter : a.Shape.Diameter * 0.5;

        [Fact]
        public void The_handheld_round_holds_the_climb_and_the_weave()
        {
            var round = Defs.Ammo("Griffin HE Handheld");
            var climb = HandheldClimb(round);
            Assert.Equal(250, climb.DesiredElevation);
            Assert.Equal(125, climb.Start1Value);
            Assert.Equal(123, climb.ElevationTolerance);
            Assert.Equal(700, climb.End1Value);
            Assert.Equal(100, climb.LeadDistance);
            Assert.Equal(0.5f, round.Trajectory.Smarts.OffsetRatio);
            Assert.Equal(30, round.Trajectory.Smarts.OffsetTime);
            Assert.Equal(350, round.Trajectory.Smarts.OffsetMinRange);
        }

        [Fact]
        public void The_climb_window_starts_at_the_ground()
        {
            // Projectile.CheckApproachCondition, DesiredElevation: the stage steers while (Start1Value - tol)^2 <= h^2 <=
            // (Start1Value + tol)^2, tol = ElevationTolerance + CollisionSize, h = height above the ground. A lower edge
            // above 0 leaves a flat shot unguided by the stage near the ground, where the weave can push it into the dirt.
            var round = Defs.Ammo("Griffin HE Handheld");
            var climb = HandheldClimb(round);
            var tol = climb.ElevationTolerance + CollisionSize(round);
            Assert.Equal(0, climb.Start1Value - tol, 3);
            Assert.Equal(climb.DesiredElevation, climb.Start1Value + tol, 3);
        }

        [Fact]
        public void The_dive_starts_far_enough_out_to_make_the_turn()
        {
            // The stage ends (EndCondition1 DistanceFromPositionC) when the round is End1Value + CollisionSize across from a
            // vertical line LeadDistance past the target, so at worst End1Value + CollisionSize - LeadDistance out. Flying level
            // at DesiredElevation and top speed, it turns at most AccelPerSec, radius R = v^2 / a. It can still turn onto the
            // target only while the target is outside that turning circle: d^2 + h^2 >= 2 h R.
            var round = Defs.Ammo("Griffin HE Handheld");
            var climb = HandheldClimb(round);
            var t = round.Trajectory;
            var topSpeed = t.DesiredSpeed + t.SpeedVariance.End;
            var radius = topSpeed * topSpeed / t.AccelPerSec;
            var diveStart = climb.End1Value + CollisionSize(round) - climb.LeadDistance;
            var h = climb.DesiredElevation;
            var needed = System.Math.Sqrt(2 * h * radius - h * h);
            Assert.True(diveStart >= needed,
                $"The dive starts {diveStart:0} m out; from {h:0} m at {topSpeed:0} m/s (turn radius {radius:0} m) it needs {needed:0} m");
        }

        [Fact]
        public void The_handheld_shot_has_no_spread()
        {
            // Inaccuracy moves the aim point up to that many metres off the target; DeviateShotAngle tilts the launch.
            Assert.Equal(0f, Defs.Ammo("Griffin HE Handheld").Trajectory.Smarts.Inaccuracy);
            Assert.Equal(0f, Defs.ByMount("AdvancedHandHeldLauncherItem").HardPoint.DeviateShotAngle);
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
                ": no round it fires has a DesiredElevation climb");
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
