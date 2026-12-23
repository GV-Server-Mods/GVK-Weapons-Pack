using System.Linq;
using Xunit;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#905: the Interior Turret's 200-round box. In game: runbook G47; in the engine: interior-box-bursts.
    public class InteriorTurretBox
    {
        [Fact]
        public void The_player_turret_starts_on_the_magazine_and_also_takes_the_box() =>
            Assert.Equal(new[] { "NATO_5p56x45mm", "AntiPersonnelTurret_Mag" }, Defs.ByMount("LargeInteriorTurret").Ammos.Select(a => a.AmmoMagazine));

        [Fact]
        public void The_NPC_turret_lists_only_the_magazine_under_its_own_part_name()
        {
            // MES restocks every ammo of the first definition with the turret's PartName.
            var npc = Defs.ByPartName("Interior Turret NPC");
            Assert.Equal("LargeInteriorTurret_NPC", Assert.Single(npc.Assignments.MountPoints).SubtypeId);
            Assert.Equal("NATO_5p56x45mm", Assert.Single(npc.Ammos).AmmoMagazine);
            Assert.Equal(0, npc.HardPoint.Loading.ShotsInBurst);
        }

        [Fact]
        public void The_burst_is_one_magazine_and_its_pause_fits_in_the_reload()
        {
            // Above 30, WeaponCore stops ending the effects in the pause; a pause above the reload would slow the magazine.
            var loading = Defs.ByMount("LargeInteriorTurret").HardPoint.Loading;
            Assert.Equal(30, loading.ShotsInBurst);
            Assert.Equal(180, loading.DelayAfterBurst);
            Assert.True(loading.DelayAfterBurst <= loading.ReloadTime);
        }

        [Fact]
        public void The_box_round_is_the_magazine_round()
        {
            // Fresh copies: AmmoDef is a class, so editing a round from Defs.Weapons would change it for the other tests.
            var magazine = Defs.AmmoProperty("Ballistics_Interior");
            var box = Defs.AmmoProperty("Ballistics_Interior_Box");
            box.AmmoMagazine = magazine.AmmoMagazine;
            box.AmmoRound = magazine.AmmoRound;
            box.TerminalName = magazine.TerminalName;
            Assert.Equivalent(magazine, box, strict: true);
        }
    }
}
