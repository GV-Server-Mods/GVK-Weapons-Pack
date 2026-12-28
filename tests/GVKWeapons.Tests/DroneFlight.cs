using System;
using System.Linq;
using VRageMath;
using Xunit;
using static Scripts.Structure.WeaponDefinition.AmmoDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#906: the Marmots' engine power went from 200 to 300 for a launch without a hitch (owner,
    // 2026-12-24), with their turning and the Offense dive kept as they were, and their circles no longer swerve.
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

        [Theory, InlineData("Offense Marmot V2"), InlineData("Defense Marmot Mode")]
        public void A_drone_holds_fire_until_its_shots_can_reach(string round)
        {
            var gun = Defs.Ammo(round).Fragment;
            Assert.InRange(gun.TimedSpawns.Proximity, 1, Defs.Ammo(gun.AmmoRound).Trajectory.MaxTrajectory);
        }

        [Fact]
        public void An_Offense_drone_dives_after_whole_bursts_with_time_to_spare()
        {
            var drone = Defs.Ammo("Offense Marmot V2");
            var gun = drone.Fragment.TimedSpawns;
            var circle = drone.Trajectory.Approaches[0];
            Assert.Equal("RelativeSpawns", circle.EndCondition1.ToString());
            Assert.Equal(0, circle.End1Value % gun.GroupSize);
            Assert.InRange(circle.End1Value, 1, gun.MaxSpawns);
            var burst = (gun.GroupSize - 1) * (gun.Interval + 1) + gun.GroupDelay;
            Assert.InRange(circle.End1Value / gun.GroupSize * burst, 1, drone.Trajectory.MaxLifeTime * 0.75);
        }

        [Fact]
        public void A_Defense_drone_has_twice_the_rounds_and_blows_up_after_three_minutes_of_fire()
        {
            var drone = Defs.Ammo("Defense Marmot Mode");
            var gun = drone.Fragment.TimedSpawns;
            Assert.Equal(2 * Defs.Ammo("Offense Marmot V2").Fragment.TimedSpawns.MaxSpawns, gun.MaxSpawns);
            Assert.Equal(0, gun.MaxSpawns % gun.GroupSize);
            var burst = (gun.GroupSize - 1) * (gun.Interval + 1) + gun.GroupDelay;
            Assert.InRange(gun.MaxSpawns / gun.GroupSize * burst / 3600d, 2.9, 3.1);
            Assert.True(gun.ParentDies && drone.AreaOfDamage.EndOfLife.Enable && !drone.AreaOfDamage.EndOfLife.ArmOnlyOnHit);
            Assert.Equal(drone.Trajectory.MaxLifeTime, drone.Trajectory.Approaches[0].End1Value);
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

        // Degrees a second over a sixth of a second; a clean circle turns 14 (Offense) or 27 (Defense).
        [Theory, InlineData("Offense Marmot V2", -3, 35), InlineData("Defense Marmot Mode", 1, 55)]
        public void The_circle_never_swerves_back(string round, double least, double most)
        {
            for (var seed = 1; seed <= 4; seed++) Circle(round, seed, least, most);
        }

        static void Circle(string round, int seed, double least, double most)
        {
            const double GridRadius = 20;
            var flight = Defs.Ammo(round).Trajectory;
            var stage = flight.Approaches[0];
            var random = new Random(seed);
            var power = flight.AccelPerSec * stage.AccelMulti;
            Vector3D sky = Vector3D.Up, place = new Vector3D(-3 * stage.OrbitRadius, stage.DesiredElevation, 0), speed = new Vector3D(0, 0, flight.DesiredSpeed);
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
                        Assert.InRange(-turned / 10, least, most);
                        turned = 0;
                    }
                }
                speed = next;
                place += speed / 60;
            }
        }

        internal static Vector3D Steered(Vector3D way, Vector3D speed, double power, double aggressiveness)
        {
            var ahead = Vector3D.Normalize(way);
            var sideways = aggressiveness * speed.Length() * Vector3D.Cross(Vector3D.Cross(way, -speed) / Math.Max(way.LengthSquared(), 1), ahead);
            var left = power * power - sideways.LengthSquared();
            return left < 0 ? Vector3D.Normalize(sideways) * power : sideways + Math.Sqrt(left) * ahead;
        }
    }
}
