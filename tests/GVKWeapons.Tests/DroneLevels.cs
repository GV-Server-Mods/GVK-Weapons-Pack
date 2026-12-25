using System;
using VRageMath;
using Xunit;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#906: WeaponCore flies a model at the up its muzzle had, so a bay that points at the sky sent its
    // drones round on their side. Their flight stage turns the model level instead. This flies the model alone with
    // WeaponCore 6e01748's own steps (Projectile.cs ProcessApproach 964-990, Projectiles.cs 407-447).
    public class DroneLevels
    {
        const double PathTurnPerTick = 0.022;   // atan(AccelPerSec / 60 / DesiredSpeed)
        const int StraightTicks = 60, LevelWithin = 180, Ticks = 900;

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
        public void The_drone_rolls_level_smoothly_whichever_way_the_bay_points(string round, double bayPitch, double heading)
        {
            var stage = Defs.Ammo(round).Trajectory.Approaches[0];
            Vector3D sky = new Vector3D(0, 1, 0), nose = Turned(new Vector3D(0, 0, -1), Vector3D.Right, bayPitch), bayUp = Turned(sky, Vector3D.Right, bayPitch);
            var goal = Turned(new Vector3D(0, 0, -1), sky, heading);
            var model = MatrixD.CreateWorld(Vector3D.Zero, nose, bayUp);
            for (var tick = 1; tick <= Ticks; tick++)
            {
                if (tick > StraightTicks)
                {
                    goal = Turned(goal, sky, 0.5);          // round the orbit, climbing and sinking with the ground
                    nose = Toward(nose, Vector3D.Normalize(goal + sky * 0.3 * Math.Sin(tick / 60.0)), PathTurnPerTick);
                }
                var before = model;
                model = tick <= StraightTicks ? MatrixD.CreateWorld(Vector3D.Zero, nose, bayUp) : Flown(stage, before, nose, sky, bayUp);
                Assert.True(model.Up.IsValid(), $"tick {tick}: the model is lost");
                Assert.True(Degrees(before.Right, model.Right) < 6, $"tick {tick}: the wings jump {Degrees(before.Right, model.Right):0} degrees");
                if (tick > StraightTicks + LevelWithin)
                    Assert.True(model.Up.Y > 0 && Math.Abs(model.Right.Y) < 0.05, $"tick {tick}: the wings lean {MathHelper.ToDegrees(Math.Asin(model.Right.Y)):0} degrees, up {model.Up.Y:0.00}");
            }
        }

        static MatrixD Flown(Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef stage, MatrixD model, Vector3D nose, Vector3D sky, Vector3D bayUp)
        {
            var perTick = MathHelper.ToRadians(stage.ModelMaximumAngleToRotate) / 60f;
            var wanted = (Vector3)(stage.AlternateModelForwardUp && stage.ModelUp == Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ModelRelativeTo.ModelRelativeToGravity ? sky : bayUp);
            if (perTick <= 0) return MatrixD.CreateWorld(Vector3D.Zero, nose, bayUp);
            return MatrixD.CreateWorld(Vector3D.Zero, Stepped((Vector3)model.Forward, (Vector3)nose, perTick), Stepped((Vector3)model.Up, wanted, perTick));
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
