using Xunit;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#761: 155 AP is the Heavy Armor shell, 155 HE the blast shell. In game: runbook G50; in the engine: 155-he-ap.
    public class CannonShells
    {
        [Fact]
        public void AP_is_the_heavy_armor_shell_and_HE_the_light_armor_one()
        {
            var ap = Defs.AmmoProperty("LargeCalibreAmmo").DamageScales.Armor;
            var he = Defs.AmmoProperty("LargeCalibreAmmoHE").DamageScales.Armor;
            Assert.Equal((3f, 0.5f), (ap.Heavy, ap.Light));
            Assert.Equal((0.5f, -1f), (he.Heavy, he.Light));
        }

        [Fact]
        public void HE_bursts_on_its_first_block_with_the_whole_blast()
        {
            // Without SkipBlocksForAOE the blast's own blocks count toward MaxObjectsHit, and it stops after one.
            var he = Defs.AmmoProperty("LargeCalibreAmmoHE");
            Assert.Equal(1, he.ObjectsHit.MaxObjectsHit);
            Assert.True(he.ObjectsHit.CountBlocks && he.ObjectsHit.SkipBlocksForAOE);
            Assert.True(he.AreaOfDamage.EndOfLife.Enable);
            Assert.Equal(6000f, he.AreaOfDamage.EndOfLife.Damage);
        }

        [Fact]
        public void AP_has_no_blast_and_no_hit_limit()
        {
            var ap = Defs.AmmoProperty("LargeCalibreAmmo");
            Assert.False(ap.AreaOfDamage.EndOfLife.Enable);
            Assert.Equal(0, ap.ObjectsHit.MaxObjectsHit);
            Assert.Equal(6000f, ap.BaseDamage);
        }
    }
}
