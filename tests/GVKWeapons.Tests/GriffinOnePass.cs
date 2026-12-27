using System.Linq;
using Xunit;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#953: a Drunk Griffin gives up after its first miss. The scenario griffin-drunk-one-pass checks the
    // flight and griffin-launch-away the launch behind; these pin what they rest on (WeaponCore a379304, Projectile.cs).
    public class GriffinOnePass
    {
        static readonly AmmoDef Drunk = Defs.Ammo("Griffin HE");
        static ApproachDef Inbound => Drunk.Trajectory.Approaches[0];
        static ApproachDef Pass => Drunk.Trajectory.Approaches[1];

        [Fact]
        public void The_way_in_never_steers()
        {
            // A stage whose start conditions are all Ignore under "or" never starts, so it only watches its end conditions.
            Assert.Equal(2, Drunk.Trajectory.Approaches.Length);
            Assert.Equal("StartOr_EndAnd", Inbound.Operators.ToString());
            Assert.Equal("Ignore", Inbound.StartCondition1.ToString());
            Assert.Equal("Ignore", Inbound.StartCondition2.ToString());
            Assert.Equal("MoveToNext", Inbound.RestartCondition.ToString()); // the only way on from a stage that never started
        }

        [Fact]
        public void The_pass_steers_at_the_target_like_plain_homing()
        {
            Assert.Equal("Target", Pass.PositionC.ToString());
            Assert.True(Pass.AdjustPositionC);
            Assert.Equal("Nothing", Pass.Elevation.ToString());
            Assert.False(Pass.TrajectoryRelativeToB);
            Assert.False(Pass.LeadRotateElevatePositionC);
            Assert.False(Pass.Orbit);
            Assert.Equal(0, Pass.DesiredElevation);
            Assert.Equal(1, Pass.AccelMulti);
            Assert.Equal(1, Pass.SpeedCapMulti);
        }

        [Fact]
        public void The_pass_ends_after_the_way_in_does()
        {
            // End1Value: metres from the target. A pass that ended nearer than it began would drop the target on the way in.
            Assert.Equal("DistanceFromTarget", Inbound.EndCondition1.ToString());
            Assert.Equal("DistanceToTarget", Pass.EndCondition1.ToString());
            Assert.True(Pass.End1Value > Inbound.End1Value);
        }

        [Fact]
        public void A_miss_drops_the_target()
        {
            // ForceRetarget counts a second target; past MaxTargets WeaponCore clears the target instead of picking again,
            // and KeepAliveAfterTargetLoss lets the missile fly on.
            Assert.Equal("ForceRetarget", Pass.EndEvent.ToString());
            Assert.Equal(1, Drunk.Trajectory.Smarts.MaxTargets);
            Assert.True(Drunk.Trajectory.Smarts.KeepAliveAfterTargetLoss);
        }

        [Fact]
        public void Only_the_Drunk_round_has_one_pass()
        {
            Assert.Null(Defs.Ammo("Griffin HE Straight").Trajectory.Approaches);
            Assert.DoesNotContain(Defs.Ammo("Griffin HE Handheld").Trajectory.Approaches,
                stage => stage.EndEvent.ToString() == "ForceRetarget");
        }
    }
}
