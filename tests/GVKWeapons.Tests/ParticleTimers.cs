using System.Globalization;
using System.IO;
using System.Linq;
using System.Xml.Linq;
using Xunit;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#911: a timer is kept short to free emitter places, but must cover what happens while the effect
    // runs (rule: docs/design/weapon-tuning-notes.md, "Particle timers"). In game: runbook G44.
    public class ParticleTimers
    {
        [Theory]
        // followed: WeaponCore moves hits and blasts with the target only until the timer ends.
        [InlineData("MD_FlakExplosion", true)]
        [InlineData("MD_155_Hit", true)]
        [InlineData("MD_155HE_Hit", true)]
        [InlineData("MD_480_Hit", true)]
        [InlineData("RailgunHitBlue", true)]
        [InlineData("MD_GunshipExplosion", true)]
        [InlineData("MD_ArcherExplosion", true)]
        [InlineData("MD_Explosion_AmmunitionSmall", true)]
        [InlineData("MD_Explosion_AmmunitionMedium", true)]
        [InlineData("MD_Muzzle_Flash_Autocannon", false)]
        [InlineData("MD_Muzzle_Flash_MediumCalibre", false)]
        [InlineData("PDTFlash", false)]
        public void The_timer_covers_every_burst_and_the_light(string name, bool followed)
        {
            var effect = Effect(name);
            var needed = 0.0;
            foreach (var part in effect.Descendants("ParticleGeneration").Where(On))
            {
                var bursts = Keys(part, "Particles per frame").Where(k => k.Value > 0).Select(k => k.Time);
                var stream = Keys(part, "Particles per second");
                var streamEnds = stream.Select((k, i) => k.Value <= 0 ? 0 : i + 1 < stream.Length ? stream[i + 1].Time : double.MaxValue);
                var last = bursts.Concat(streamEnds).DefaultIfEmpty(0).Max();
                var tail = Const(part, "Life var");
                if (followed && Const(part, "Motion inheritance") > 0) tail += Const(part, "Life");
                needed = System.Math.Max(needed, last + tail);
            }
            foreach (var light in effect.Descendants("ParticleLight").Where(On))
            {
                var intensity = Keys(light, "Intensity");
                var lit = System.Array.FindLastIndex(intensity, k => k.Value > 0);
                if (lit >= 0) needed = System.Math.Max(needed, lit + 1 < intensity.Length ? intensity[lit + 1].Time : double.MaxValue);
            }
            var timer = Number(effect.Element("DurationMin").Value);
            Assert.True(timer > 0 && timer >= needed, $"{name}: DurationMin {timer} s, needs {needed:0.###} s");
        }

        static XElement Effect(string name) =>
            Directory.GetFiles(Path.Combine(Root(), "Content", "Data", "Particles"), "*.sbc")
                .SelectMany(f => XDocument.Load(f).Descendants("ParticleEffect"))
                .Single(e => ((string)e.Element("Id").Attribute("Subtype") ?? (string)e.Element("Id").Element("SubtypeId")) == name);

        static string Root()
        {
            var dir = new DirectoryInfo(System.AppContext.BaseDirectory);
            while (!File.Exists(Path.Combine(dir.FullName, "setk.ini"))) dir = dir.Parent;
            return dir.FullName;
        }

        static XElement Property(XElement owner, string name) =>
            owner.Element("Properties").Elements("Property").FirstOrDefault(p => (string)p.Attribute("Name") == name);

        static bool On(XElement owner) => (string)Property(owner, "Enabled")?.Element("ValueBool") != "false";

        static double Const(XElement owner, string name) => Number((string)Property(owner, name)?.Element("ValueFloat") ?? "0");

        static (double Time, double Value)[] Keys(XElement owner, string name) =>
            Property(owner, name)?.Element("Keys")?.Elements("Key")
                .Select(k => (Number(k.Element("Time").Value), Number(k.Element("ValueFloat").Value))).ToArray()
            ?? new (double, double)[0];

        static double Number(string text) => double.Parse(text, CultureInfo.InvariantCulture);
    }
}
