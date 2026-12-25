using System;
using System.Linq;
using VRageMath;
using Xunit;
using static Scripts.Structure.WeaponDefinition.AmmoDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#906: the Marmots' engine power went from 200 to 300 for a launch without a hitch (owner,
    // 2026-12-24), with their circles and the Offense dive kept as they were, and the Defense circle no longer swerves.
    // Steering as in WeaponCore 4da52ab: Projectile.cs RunSmart, ApproachOrbits and SetNavTargetOffset.
    public class DroneFlight
    {
        const double TurningPower = 200;

        [Theory, InlineData("Offense Marmot V2"), InlineData("Defense Marmot Mode")]
        public void Every_stage_turns_with_the_power_the_owner_approved(string round)
        {
            var flight = Defs.Ammo(round).Trajectory;
            Assert.All(flight.Approaches, s => Assert.InRange(flight.AccelPerSec * s.AccelMulti, TurningPower - 0.1, TurningPower + 0.1));
        }

        [Fact]
        public void The_dive_is_plain_flight_at_the_target()
        {
            var dive = Defs.Ammo("Offense Marmot V2").Trajectory.Approaches.Last();
            Assert.Equal("ReaquiredTarget", dive.StartCondition1.ToString());
            Assert.Equal("Target", dive.PositionC.ToString());
            Assert.Equal("Nothing", dive.Elevation.ToString());
            Assert.Equal(0, dive.Start1Value + dive.DesiredElevation + dive.LeadDistance + dive.OffsetMinRadius);
            Assert.False(dive.Orbit || dive.TrajectoryRelativeToB || dive.LeadRotateElevatePositionC || dive.SwapNavigationType);
            Assert.False(dive.TargetAvoidance || dive.SelfAvoidance || dive.SelfPhasing || dive.DisableAvoidance || dive.ToggleIngoreVoxels);
            Assert.False(dive.IgnoreAntiSmart || dive.NoTimedSpawns);
        }

        [Theory, InlineData(1), InlineData(2), InlineData(3), InlineData(4)]
        public void The_defense_circle_always_turns_the_same_way(int seed)
        {
            const double GridRadius = 20;
            var flight = Defs.Ammo("Defense Marmot Mode").Trajectory;
            var stage = flight.Approaches[0];
            var random = new Random(seed);
            var power = flight.AccelPerSec * stage.AccelMulti;
            Vector3D sky = Vector3D.Up, place = new Vector3D(-900, stage.DesiredElevation, 0), speed = new Vector3D(0, 0, flight.DesiredSpeed);
            Vector3D shift = Vector3D.Zero, nudge = Vector3D.Zero;
            double shiftSize = 0, turned = 0;
            for (var tick = 0; tick < 60 * 60; tick++)
            {
                if (tick % stage.OffsetTime == 0)
                {
                    shift = Vector3D.Normalize(new Vector3D(random.NextDouble() - 0.5, random.NextDouble() - 0.5, random.NextDouble() - 0.5)) * shiftSize;
                    shiftSize = stage.OffsetMinRadius;
                }
                var nose = Vector3D.Normalize(speed);
                if (tick % flight.Smarts.OffsetTime == 0)
                {
                    var side = Vector3D.CalculatePerpendicularVector(nose);
                    nudge = Vector3D.Transform(side, MatrixD.CreateFromAxisAngle(nose, random.NextDouble() * MathHelper.TwoPi)) * flight.Smarts.OffsetRatio;
                }
                var middle = new Vector3D(shift.X, stage.DesiredElevation, shift.Z);
                var outward = Vector3D.Transform(Vector3D.Normalize(middle - place), new QuaternionD(sky, 0.08));
                var way = middle + outward * (stage.OrbitRadius + GridRadius) - place;
                var push = Steered(way, speed, power, flight.Smarts.Aggressiveness) + nudge * power;
                var next = speed + push / 60;
                if (next.Length() > flight.DesiredSpeed) next = Vector3D.Normalize(next) * flight.DesiredSpeed;
                if (tick > 20 * 60)
                {
                    turned += MathHelper.ToDegrees(Math.Asin(Vector3D.Dot(Vector3D.Cross(Vector3D.Normalize(speed), Vector3D.Normalize(next)), sky))) * 60;
                    if (tick % 10 == 0)
                    {
                        Assert.InRange(-turned / 10, 1, 55);   // a steady circle turns 27 degrees a second
                        turned = 0;
                    }
                }
                speed = next;
                place += speed / 60;
            }
        }

        static Vector3D Steered(Vector3D way, Vector3D speed, double power, double aggressiveness)
        {
            var ahead = Vector3D.Normalize(way);
            var sideways = aggressiveness * speed.Length() * Vector3D.Cross(Vector3D.Cross(way, -speed) / Math.Max(way.LengthSquared(), 1), ahead);
            var left = power * power - sideways.LengthSquared();
            return left < 0 ? Vector3D.Normalize(sideways) * power : sideways + Math.Sqrt(left) * ahead;
        }
    }
}
