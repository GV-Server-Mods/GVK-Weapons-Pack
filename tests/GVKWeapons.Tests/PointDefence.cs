using System;
using System.Linq;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.TargetingDef;

namespace GVKWeapons.Tests
{
    // Runbook G10 (hub #759, #760; decision 2026-11-27-griffin-modes-and-pd-balance; GVK_Weapons 4179b8a, b42496c).
    // In game: one salvo per defender.
    //
    // WeaponCore's rule for a hit on a projectile (BDCarrillo/WeaponCore 3736895, the Workshop 3154371364 build;
    // Ash-LikeSnow/WeaponCore master 6e01748 in brackets):
    // - A projectile starts with BaseHealthPool = AmmoDef.Health (Projectile.cs:159 [159]; AmmoConstants.cs:1515 [1515]).
    // - Each hit takes (float)HealthHitModifier, and a modifier of 0 or less counts as 1 (AmmoConstants.cs:1362-1363
    //   [1362-1363]). VirtualBeams multiplies it by the beam's hits; FallOff scales it only when
    //   FallOff.MinMultipler is above 0 and not 1 (SessionDamageMgr.cs:1319-1331 [1170-1182]).
    // - If that is >= the remaining health the projectile is destroyed, otherwise the health drops by it
    //   (SessionDamageMgr.cs:1341-1364 [1192-1214]). An attacker with MaxIntegrity > 0 skips projectiles above it
    //   (SessionDamageMgr.cs:1314-1316 [1165-1167]).
    // - An end-of-life burst hits every live projectile inside EndOfLifeRadius, once each, by the same rule,
    //   when the shooting weapon tracks projectiles (Projectiles.cs:463-478 [463-478]).
    public class PointDefence
    {
        static int HitsToKill(AmmoDef attacker, AmmoDef target)
        {
            Assert.False(attacker.Beams.VirtualBeams, $"{attacker.AmmoRound}: VirtualBeams multiplies the hit");
            var minMult = attacker.DamageScales.FallOff.MinMultipler;
            Assert.False(minMult > 0 && Math.Abs(minMult - 1) > 1e-6, $"{attacker.AmmoRound}: FallOff scales the hit with range");
            var maxIntegrity = attacker.DamageScales.MaxIntegrity;
            Assert.False(maxIntegrity > 0 && target.Health > maxIntegrity, $"{attacker.AmmoRound}: MaxIntegrity skips {target.AmmoRound}");

            var raw = attacker.DamageScales.HealthHitModifier;
            var damage = (float)(raw > 0 ? raw : 1);
            var health = target.Health;
            for (var hits = 1; hits < 10000; hits++)
            {
                if (damage >= health) return hits;
                health -= damage;
            }
            throw new InvalidOperationException("never dies");
        }

        static readonly AmmoDef Drunk = Defs.Ammo("Griffin HE");
        static readonly AmmoDef Straight = Defs.Ammo("Griffin HE Straight");
        static readonly AmmoDef Tuukka = Defs.Ammo("Missiles_HeavyMissile");

        public static readonly TheoryData<string> Gatlings = new TheoryData<string>
        {
            "Sentinel Turret", "CIWS Large", "CWIS", "Avenger Left", "Avenger Right",
        };

        [Fact]
        public void Targets_are_the_ones_the_balance_names()
        {
            Assert.Equal("Griffin HE (Drunk)", Drunk.TerminalName);
            Assert.Equal("Griffin HE (Straight)", Straight.TerminalName);
            Assert.Equal("Tuukka HE", Tuukka.TerminalName);
        }

        [Theory]
        [MemberData(nameof(Gatlings))]
        public void Gatling_hits_to_kill(string partName)
        {
            var gatling = Defs.ByPartName(partName);
            var ammo = gatling.Ammos.Single(a => a.AmmoRound == "NATO_25x184mm");
            Assert.Equal(1, HitsToKill(ammo, Straight));
            Assert.Equal(2, HitsToKill(ammo, Drunk));
            Assert.Equal(13, HitsToKill(ammo, Tuukka));
        }

        [Theory]
        [MemberData(nameof(Gatlings))]
        public void Gatling_holds_fire_10_ticks_after_losing_a_target(string partName)
        {
            Assert.Equal(10, Defs.ByPartName(partName).HardPoint.DelayCeaseFire);
        }

        [Fact]
        public void PD_COIL_hits_to_kill()
        {
            var pd = Defs.ByPartName("Laser Anti-Missile");
            var beam = pd.Ammos.Single(a => a.AmmoRound == "Lasers_AMS");
            Assert.Equal(1, HitsToKill(beam, Straight));
            Assert.Equal(1, HitsToKill(beam, Drunk));
            Assert.Equal(12, HitsToKill(beam, Tuukka));
        }

        [Fact]
        public void One_Proximity_Flak_burst_within_101_m_kills_each_missile()
        {
            var flak = Defs.ByMount("LargeBlockMediumCalibreTurret");
            Assert.Contains(Threat.Projectiles, flak.Targeting.Threats);
            var shell = flak.Ammos.Single(a => a.AmmoRound == "Proximity Flak");
            var eol = shell.AreaOfDamage.EndOfLife;
            Assert.True(eol.Enable);
            Assert.Equal(101d, eol.Radius);
            Assert.Equal(1, HitsToKill(shell, Straight));
            Assert.Equal(1, HitsToKill(shell, Drunk));
            Assert.Equal(1, HitsToKill(shell, Tuukka));
        }
    }
}
