using System.Linq;
using static Scripts.Structure.WeaponDefinition;

namespace GVKWeapons.Tests
{
    // Runbook G11 (GVK_Weapons 74d2ece, f92dcd6, 392d2d9, 6d4822e; decisions 2026-12-05-small-vs-large-cut-stays and
    // 2026-12-05-explicit-grid-scales-and-coreparts-comment-cleanup). In game: the WeaponCore log at load, and firing.
    public class CorePartsCleanup
    {
        [Theory]
        [InlineData("LargeBlockTorpedoLauncher")]
        [InlineData("SmallBlockTorpedoLauncher")]
        public void Torpedo_launchers_load_only_Torpedo_Heavy(string mount)
        {
            var launcher = Defs.ByMount(mount);
            Assert.Equal(new[] { "Torpedo_Heavy" }, launcher.Ammos.Select(a => a.AmmoRound).ToArray());
            Assert.Equal(0, launcher.Ammos[0].Fragment.Fragments);
        }

        [Fact]
        public void Gatling_collision_size_is_1_m()
        {
            // WeaponCore's CollisionShape: a LineShape keeps Diameter as its CollisionSize, and it logs
            // "<AmmoRound> has large largeCollisionSize" above 5 m (AmmoConstants.cs:1270-1287 and 616, both builds).
            var shape = Defs.Ammo("NATO_25x184mm").Shape;
            Assert.Equal("LineShape", shape.Shape.ToString());
            Assert.Equal(1d, shape.Diameter);
        }

        [Theory]
        [InlineData("200mm DU")]
        [InlineData("LargeRailgunSabot_NPC")]
        [InlineData("LargeRailgunSabot_NPC_Fragment")]
        [InlineData("Ballistics_Flak_Fragment")]
        [InlineData("Impact Flak")]
        [InlineData("Torpedo_Heavy")]
        public void Large_grid_shots_keep_the_25_percent_cut_on_small_grids(string ammoRound)
        {
            // WeaponCore cuts a large-grid weapon's direct damage on a small grid to 25% only when both grid scales
            // are below 0 (SessionDamageMgr.cs:643-644 Workshop build, 494-495 master), unless the server sets
            // DisableSmallVsLargeBuff.
            var grids = Defs.Ammo(ammoRound).DamageScales.Grids;
            Assert.True(grids.Large < 0 && grids.Small < 0, $"{ammoRound}: Large {grids.Large}, Small {grids.Small}");
        }

        [Fact]
        public void NPC_MAC_spawns_its_fragment_and_the_player_MAC_none()
        {
            var npcMac = Defs.Weapons.Single(w => w.Ammos.Any(a => a.AmmoRound == "LargeRailgunSabot_NPC"));
            var round = npcMac.Ammos.Single(a => a.AmmoRound == "LargeRailgunSabot_NPC");
            Assert.Equal("LargeRailgunSabot_NPC_Fragment", round.Fragment.AmmoRound);
            Assert.Equal(1, round.Fragment.Fragments);
            // WeaponCore only finds a fragment among the same weapon's Ammos.
            Assert.Contains(npcMac.Ammos, a => a.AmmoRound == "LargeRailgunSabot_NPC_Fragment");
            Assert.Equal(0, npcMac.Ammos.Single(a => a.AmmoRound == "LargeRailgunSabot_NPC_Fragment").Fragment.Fragments);

            Assert.Equal(0, Defs.Ammo("200mm DU").Fragment.Fragments);
        }
    }
}
