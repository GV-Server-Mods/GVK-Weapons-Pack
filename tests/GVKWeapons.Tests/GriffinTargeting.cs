namespace GVKWeapons.Tests
{
    // Runbook G1 (hub #357, GVK_Weapons 3e969fd): the handheld Griffin targets 0 to 2,500 m.
    // In game: a lock at 300 and 1,800 m, none past 2,500 m, and a hit.
    public class GriffinTargeting
    {
        static readonly Scripts.Structure.WeaponDefinition Handheld = Defs.ByMount("AdvancedHandHeldLauncherItem");

        [Fact]
        public void Handheld_Griffin_targets_0_to_2500_m()
        {
            Assert.Equal("Griffin Launcher", Handheld.HardPoint.PartName);
            Assert.Equal(0f, Handheld.Targeting.MinTargetDistance);
            Assert.Equal(2500f, Handheld.Targeting.MaxTargetDistance);
        }

        [Fact]
        public void Every_round_it_fires_flies_past_2500_m()
        {
            foreach (var ammo in Defs.Flies(Handheld))
                Assert.True(ammo.Trajectory.MaxTrajectory >= 2500f, $"{ammo.AmmoRound} flies {ammo.Trajectory.MaxTrajectory} m");
        }
    }
}
