using System;
using System.IO;
using System.Linq;
using System.Xml.Linq;
using System.Xml.Serialization;
using VRageMath;
using Xunit;

namespace GVKWeapons.Tests
{
    // Hub GVK-Settings#912: the 480mm shell's case is olive drab (owner, 2026-12-23) through DefaultColor, which setk's
    // engine can't report. The look in game: runbook G45.
    public class ShellPaint
    {
        const float MetalBrightness = 0.546f; // mean of PaintedMetalColorable_cm, the case's metal

        [Fact]
        public void The_shell_case_shows_as_olive_drab()
        {
            var element = XDocument.Load(Path.Combine(Root(), "Content", "Data", "AmmoMagazines_Ship.sbc")).Descendants("AmmoMagazine")
                .Single(m => (string)m.Element("Id").Element("SubtypeId") == "Ballistics_HeavyCannon").Element("DefaultColor");
            Color color;
            using (var reader = element.CreateReader())
                color = (Color)new XmlSerializer(typeof(Color), new XmlRootAttribute("DefaultColor")).Deserialize(reader);

            // The game's paint: ColorToHSVDX11, then ColorizeGray (PixelUtilsMaterials.hlsli) with its (0, 0.8, -0.1) offset
            var mask = color.ColorToHSVDX11();
            var shown = new Vector3(mask.X, mask.Y + 0.8f, MetalBrightness + mask.Z - 0.1f).HSVtoColor();
            Assert.InRange(shown.R, 0x5D - 2, 0x5D + 2);
            Assert.InRange(shown.G, 0x58 - 2, 0x58 + 2);
            Assert.InRange(shown.B, 0x35 - 2, 0x35 + 2);
        }

        static string Root()
        {
            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (!File.Exists(Path.Combine(dir.FullName, "setk.ini"))) dir = dir.Parent;
            return dir.FullName;
        }
    }
}
