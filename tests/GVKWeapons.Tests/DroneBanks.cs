using System;
using VRageMath;
using Xunit;
using static Scripts.Structure.WeaponDefinition.AmmoDef;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#906: WeaponCore flies a model at the up its muzzle had, so a bay that points at the sky sent its
    // drones round on their side. Their flight stage banks the model into its turns instead. This flies the model alone
    // with WeaponCore 4da52ab's own steps (Projectile.cs GetModelRotateDirection, Projectiles.cs 407-447).
    public class DroneBanks
    {
        const double Gravity = 9.81;
        const int StraightTicks = 60, DunesUntil = 600, SteadyFrom = 1000, Ticks = 1200;

        public static TheoryData<string, double, double> Launches()
        {
            var cases = new TheoryData<string, double, double>();
            foreach (var round in new[] { "Offense Marmot V2", "Defense Marmot Mode" })
                foreach (var pitch in new[] { 0.0, 45, 90, 135, 180, -45 })
                    for (var heading = 0; heading < 360; heading += 30)
                        cases.Add(round, pitch, heading);
            return cases;
        }

        [Theory, MemberData(nameof(Launches))]
        public void The_drone_banks_smoothly_into_its_turn_whichever_way_the_bay_points(string round, double bayPitch, double heading)
        {
            var flight = Defs.Ammo(round).Trajectory;
            var stage = flight.Approaches[0];
            var turnPerSecond = flight.DesiredSpeed / stage.OrbitRadius;
            var pathTurnPerTick = Math.Atan(flight.AccelPerSec * stage.AccelMulti / 60 / flight.DesiredSpeed);
            var lean = MathHelper.ToDegrees(Math.Atan(flight.DesiredSpeed * turnPerSecond / Gravity));
            Vector3D sky = new Vector3D(0, 1, 0), nose = Turned(new Vector3D(0, 0, -1), Vector3D.Right, bayPitch), bayUp = Turned(sky, Vector3D.Right, bayPitch);
            var goal = Turned(new Vector3D(0, 0, -1), sky, heading);
            var model = MatrixD.CreateWorld(Vector3D.Zero, nose, bayUp);
            Vector3D oneAgo = nose, twoAgo = nose;
            for (var tick = 1; tick <= Ticks; tick++)
            {
                if (tick > StraightTicks)
                {
                    goal = Turned(goal, sky, MathHelper.ToDegrees(turnPerSecond / 60));
                    var climb = tick <= DunesUntil ? 0.3 * Math.Sin(tick / 60.0) : 0;
                    nose = Toward(nose, Vector3D.Normalize(goal + sky * climb), pathTurnPerTick);
                }
                var push = (nose - twoAgo) * flight.DesiredSpeed * 30;
                twoAgo = oneAgo;
                oneAgo = nose;
                var before = model;
                model = tick <= StraightTicks ? MatrixD.CreateWorld(Vector3D.Zero, nose, bayUp) : Flown(flight, before, nose, push, sky, bayUp);
                Assert.True(model.Up.IsValid(), $"tick {tick}: the model is lost");
                Assert.True(Degrees(before.Right, model.Right) < 6, $"tick {tick}: the wings jump {Degrees(before.Right, model.Right):0} degrees");
                if (tick <= SteadyFrom) continue;
                Assert.True(Vector3D.Dot(model.Up, push) > 0, $"tick {tick}: leans out of the turn");
                var offPath = Degrees(model.Forward, nose);
                Assert.True(offPath < 1, $"tick {tick}: the nose points {offPath:0.0} degrees off the path");
                Assert.True(Math.Abs(Degrees(model.Up, sky) - lean) < 5, $"tick {tick}: leans {Degrees(model.Up, sky):0} degrees, not {lean:0}");
            }
        }

        // Owner, 2026-12-24, of 30 degrees a second: "during quick redirects the drone would slide laterally rather than
        // bank and pitch along that route".
        [Theory, InlineData("Offense Marmot V2"), InlineData("Defense Marmot Mode")]
        public void The_nose_keeps_to_the_path_through_the_hardest_quarter_turn(string round)
        {
            var flight = Defs.Ammo(round).Trajectory;
            var perTick = Math.Atan(flight.AccelPerSec * flight.Approaches[0].AccelMulti / 60 / flight.DesiredSpeed);
            Vector3D sky = Vector3D.Up, nose = Vector3D.Forward, goal = Vector3D.Right, oneAgo = nose, twoAgo = nose;
            var model = MatrixD.Identity;
            for (var tick = 1; tick <= 90; tick++)
            {
                nose = Toward(nose, goal, perTick);
                var push = (nose - twoAgo) * flight.DesiredSpeed * 30;
                twoAgo = oneAgo;
                oneAgo = nose;
                model = Flown(flight, model, nose, push, sky, sky);
                Assert.True(Degrees(model.Forward, nose) < 20, $"tick {tick}: slides {Degrees(model.Forward, nose):0} degrees off its nose");
            }
        }

        // Owner, 2026-12-24: "they fly quite far before steering now with that animation added in". Up to 50 m from the
        // bay is 36 m from where the slide ends. The slower a drone turns off, the quicker its path bends under its nose.
        [Theory, InlineData("Offense Marmot V2"), InlineData("Defense Marmot Mode")]
        public void A_launched_drone_turns_off_early_and_does_not_slide(string round)
        {
            var flight = Defs.Ammo(round).Trajectory;
            Vector3D sky = Vector3D.Up, target = Vector3D.Right * 1500, place = Vector3D.Zero, speed = Vector3D.Forward * flight.AccelPerSec / 60;
            Vector3D oneAgo = speed, twoAgo = speed;
            var model = MatrixD.Identity;
            double flown = 0, turnedAt = 0;
            for (var tick = 1; tick <= 180; tick++)
            {
                var steers = flown >= flight.Smarts.TrackingDelay && speed.Length() >= flight.Smarts.MinTurnSpeed;
                speed += (steers ? DroneFlight.Steered(target - place, speed, flight.AccelPerSec * flight.Approaches[0].AccelMulti, flight.Smarts.Aggressiveness)
                    : Vector3D.Normalize(speed) * flight.AccelPerSec) / 60;
                if (speed.Length() > flight.DesiredSpeed) speed = Vector3D.Normalize(speed) * flight.DesiredSpeed;
                place += speed / 60;
                flown += speed.Length() / 60;
                var nose = Vector3D.Normalize(speed);
                model = steers ? Flown(flight, model, nose, (speed - twoAgo) * 30, sky, sky) : MatrixD.CreateWorld(Vector3D.Zero, nose, sky);
                twoAgo = oneAgo;
                oneAgo = speed;
                Assert.True(Degrees(model.Forward, nose) < 20, $"tick {tick}: slides {Degrees(model.Forward, nose):0} degrees off its nose");
                if (turnedAt == 0 && Degrees(nose, Vector3D.Forward) > 10) turnedAt = place.Length();
            }
            Assert.InRange(turnedAt, 1, 36);
        }

        static MatrixD Flown(TrajectoryDef flight, MatrixD model, Vector3D nose, Vector3D push, Vector3D sky, Vector3D bayUp)
        {
            var stage = flight.Approaches[0];
            var perTick = MathHelper.ToRadians(stage.ModelMaximumAngleToRotate) / 60f;
            if (perTick <= 0 || !stage.AlternateModelForwardUp || stage.ModelUp != TrajectoryDef.ApproachDef.ModelRelativeTo.ModelAcceleration)
                return MatrixD.CreateWorld(Vector3D.Zero, nose, bayUp);
            var wanted = Vector3D.Normalize(push + (flight.GravityMultiplier > 0 ? sky * Gravity : Vector3D.Zero));
            return MatrixD.CreateWorld(Vector3D.Zero, Stepped((Vector3)model.Forward, (Vector3)nose, perTick), Stepped((Vector3)model.Up, (Vector3)(wanted.IsValid() ? wanted : bayUp), perTick));
        }

        static Vector3D Stepped(Vector3 now, Vector3 wanted, float perTick)
        {
            if (Math.Abs(VRage.Utils.MyUtils.GetAngleBetweenVectors(now, wanted)) < perTick) return wanted;
            MatrixD turn = Matrix.CreateFromAxisAngle(Vector3.Cross(now, wanted).Normalized(), perTick);
            return Vector3D.Transform((Vector3D)now, turn);
        }

        static Vector3D Turned(Vector3D v, Vector3D axis, double degrees)
        {
            return Vector3D.Transform(v, MatrixD.CreateFromAxisAngle(axis, MathHelper.ToRadians(degrees)));
        }

        static Vector3D Toward(Vector3D now, Vector3D goal, double most)
        {
            var angle = Math.Acos(MathHelper.Clamp(Vector3D.Dot(now, goal), -1, 1));
            if (angle <= most) return goal;
            var axis = Vector3D.Cross(now, goal);
            if (axis.LengthSquared() < 1e-9) axis = Vector3D.CalculatePerpendicularVector(now);
            return Vector3D.Normalize(Vector3D.Transform(now, MatrixD.CreateFromAxisAngle(Vector3D.Normalize(axis), most)));
        }

        static double Degrees(Vector3D a, Vector3D b)
        {
            return MathHelper.ToDegrees(Math.Acos(MathHelper.Clamp(Vector3D.Dot(a, b), -1, 1)));
        }
    }
}
