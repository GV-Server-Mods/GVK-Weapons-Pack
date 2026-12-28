using System;
using Xunit;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#896/#893: Workshop WeaponCore 4da52ab went back to master steering, where SteeringLimit > 0
    // (advanced steering, Projectile.cs ProNavControl) sets the nose from the velocity each tick. The nose then swings
    // no faster than the path bends, at most atan(AccelPerSec / 60 / speed) a tick, so it is quickest when steering
    // starts at MinTurnSpeed. The owner accepted 0.15 rad a tick on the Tuukka as a swing, not a snap (G32, 2026-12-20).
    // DegreesPerSecLimit is not used: it lets the nose point off the path. In game: runbook G41.
    public class SmartSteering
    {
        const double AcceptedSwingRadPerTick = 0.15;

        public static TheoryData<string, double> Rounds => new TheoryData<string, double>
        {
            { "Missiles_HeavyMissile", 90 },  // Tuukka HE
            { "Missiles_Siege", 90 },         // Longsword MIRV
            { "Griffin HE", 90 },
            { "Griffin HE Straight", 90 },
            { "Griffin HE Handheld", 90 },
            { "Torpedo_Heavy", 90 },          // Harpoon HE
            { "Offense Marmot V2", 150 },
            { "Defense Marmot Mode", 150 },
        };

        [Theory, MemberData(nameof(Rounds))]
        public void The_nose_follows_the_path_with_the_full_turn(string round, double steeringLimit)
        {
            Assert.Equal(steeringLimit, Defs.Ammo(round).Trajectory.Smarts.SteeringLimit);
        }

        public static TheoryData<string> RoundNames
        {
            get
            {
                var names = new TheoryData<string>();
                foreach (var row in Rounds) names.Add((string)row[0]);
                return names;
            }
        }

        [Theory, MemberData(nameof(RoundNames))]
        public void Steering_starts_fast_enough_that_the_nose_swings_and_does_not_snap(string round)
        {
            var t = Defs.Ammo(round).Trajectory;
            Assert.True(t.Smarts.MinTurnSpeed > 0, round + " steers from a standstill (MinTurnSpeed 0)");
            var swing = Math.Atan(t.AccelPerSec / 60.0 / t.Smarts.MinTurnSpeed);
            Assert.True(swing <= AcceptedSwingRadPerTick,
                $"{round}: the nose can swing {swing:0.000} rad a tick at {t.Smarts.MinTurnSpeed} m/s");
        }
    }
}
