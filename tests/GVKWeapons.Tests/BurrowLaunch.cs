using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Xml.Linq;
using VRageMath;
using VRageRender.Import;
using Xunit;
using static Scripts.Structure;
using static Scripts.Structure.WeaponDefinition.AnimationDef;
using static Scripts.Structure.WeaponDefinition.AnimationDef.PartAnimationSetDef;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove;

namespace GVKWeapons.Tests
{
    // Plays the Burrow Drone Bay's animations on its exported models the way WeaponCore does (SessionAnimationMgr.cs
    // CompileAnimationMoves and ProcessAnimations at 6e01748), so a drone that slides out would reach the very spot where
    // the flying one appears, wings open, on the tick it does. Set BURROW_POSES to a file to write every part's place on every tick of the three
    // launches; Source/BurrowDroneBay/tools/check_clearance.py reads it.
    public class BurrowLaunch
    {
        const double ShutDeg = 0.5;
        const string Craft = "drone_1";      // the one drone whose wings move: it makes every launch
        static readonly string[] CraftParts = { Craft, "wing_r", "wing_l", "fin_r", "fin_l" };

        static readonly WeaponDefinition Bay = Defs.ByMount("ARYX_Small_Sidekick_Hangar");
        static readonly int Launch = Bay.HardPoint.Loading.DelayUntilFire;

        // The three launches as a full bay makes them: each begins on the tick of the last one's shot, or the one after.
        [Theory, InlineData(0), InlineData(1)]
        public void Each_drone_leaves_its_place_and_ends_open_on_the_flying_drones_spot_and_vanishes_as_it_spawns(int pause)
        {
            var model = new BayModel();
            Player before = null;
            for (var bay = 1; bay <= 3; bay++)
            {
                var parked = "drone_" + bay;
                var place = model.World(parked);
                var player = new Player(model, EventTriggers.PreFire, "muzzle_projectile_" + bay);
                var last = Matrix.Identity;
                for (var tick = 0; tick < Launch; tick++)
                {
                    last = model.World(Craft);
                    before?.Tick();
                    player.Tick();
                    Assert.True(model.Parts[Craft].Shown != (bay > 1 && model.Parts[parked].Shown), $"launch {bay}, tick {tick}: two drones in one place, or none");
                    Assert.All(CraftParts, p => Assert.Equal(model.Parts[Craft].Shown, model.Parts[p].Shown));
                    if (tick == 1)
                    {
                        Assert.True(model.Parts[Craft].Shown);
                        Assert.True(Vector3.Distance(model.World(Craft).Translation, place.Translation) < 0.001f && Turned(model.World(Craft), place) < 0.05, $"launch {bay} doesn't begin where its drone is parked");
                        Assert.All(CraftParts, p => Assert.True(p == Craft || Turned(model.Parts[p].Local, model.Parts[p].Rest) < 0.05, p + " isn't folded"));
                    }
                }

                var muzzle = model.Dummies["muzzle_projectile_" + bay];
                Assert.All(CraftParts, p => Assert.True(Turned(model.World(p), muzzle) < 0.05, $"{p} is {Turned(model.World(p), muzzle):0.00} degrees off"));
                var next = model.World(Craft).Translation + (model.World(Craft).Translation - last.Translation);
                Assert.True(Vector3.Distance(next, muzzle.Translation) < 0.001f, $"the drone would be at {next}, the flying one starts at {muzzle.Translation}");

                if (pause == 1)
                {
                    player.Tick();      // the tick of the shot
                    Assert.All(CraftParts, p => Assert.False(model.Parts[p].Shown, p + " is still there beside the flying drone"));
                }
                before = player;
            }
            while (before.Tick()) { }
            Assert.All(model.DroneParts(), p => Assert.False(p.Value.Shown, p.Key + " is still there after three launches"));
        }

        // A shot's first move is at a 60th of AccelPerSec; from then on it gains that much before each move (Projectile.cs
        // Start and RunSmart, Projectiles.cs UpdateState at 4da52ab).
        [Theory, InlineData("Offense Marmot V2"), InlineData("Defense Marmot Mode")]
        public void The_flying_drone_is_never_slower_than_the_slide(string round)
        {
            var model = new BayModel();
            var player = new Player(model, EventTriggers.PreFire, "muzzle_projectile_1");
            Vector3 before = Vector3.Zero, last = Vector3.Zero;
            for (var tick = 0; tick < Launch; tick++)
            {
                before = last;
                last = model.World("drone_1").Translation;
                player.Tick();
            }
            var slide = Vector3.Distance(last, before);
            var gain = Defs.Ammo(round).Trajectory.AccelPerSec / 60.0;
            for (var move = 1; move < 20; move++)
                Assert.True(gain * (move + 2) / 60 >= slide - 0.0001, $"move {move}: {gain * (move + 2):0.0} m/s after a slide at {slide * 60:0.0} m/s");
        }

        // Counts sprites as the engine does (VRage.Render11 MyGPUEmitter.cs Update, MyAnimatedProperty.cs GetInterpolatedValue).
        [Theory, InlineData(30), InlineData(60), InlineData(144)]
        public void The_engine_flames_burn_from_the_flying_drones_first_moments(int fps)
        {
            var names = new[] { "Offense Marmot V2", "Defense Marmot Mode" }.Select(r => Defs.Ammo(r).AmmoGraphics.Particles.Ammo.Name).Distinct();
            foreach (var name in names)
            {
                var flames = XDocument.Load(Path.Combine(BayModel.ModRoot(), "Content", "Data", "Particles", name + ".sbc")).Descendants("ParticleGeneration").ToList();
                Assert.Equal(4, flames.Count);
                foreach (var flame in flames)
                {
                    var born = Sprites(flame, fps, 3);
                    var life = Number(Setting(flame, "Life").Element("ValueFloat"));
                    Assert.InRange(born[0], 0, 0.05);
                    for (var time = 0.05; time < 3; time += 0.01)
                        Assert.InRange(born.Count(b => b <= time && time < b + life), 1, 4);
                }
            }
        }

        // WeaponCore hangs an event's effect on the part that has the named marker, turned as the marker, its offset along the
        // part's own axes (SessionAnimationMgr.cs ProcessParticles, 4da52ab), and takes it off at the shot.
        [Theory, InlineData(1), InlineData(2), InlineData(3)]
        public void A_sliding_drone_has_smaller_flames_on_the_same_nozzles_and_none_behind_the_bay(int bay)
        {
            var events = Bay.Animations.EventParticles[EventTriggers.PreFire];
            Assert.Equal(2, events.Length);
            var flying = Defs.Ammo("Offense Marmot V2").AmmoGraphics.Particles.Ammo;
            var full = Flames(flying.Name).Select(f => (Vector3)flying.Offset + f.Root).ToList();
            foreach (var flame in events)
            {
                var model = new BayModel();
                var marker = model.Parts[flame.EmptyNames.Single().Substring("subpart_".Length)];
                Assert.Equal(Craft, marker.Parent);
                var small = Flames(flame.Particle.Name);
                Assert.All(small, f => Assert.True(f.Root.Length() < 0.02f && f.Length < 0.35 * Flames(flying.Name)[0].Length && f.Width < 0.65 * Flames(flying.Name)[0].Width));
                Assert.True(Vector3.Dot(marker.Rest.Backward, Vector3.Backward) > 0.9999f, "the flame doesn't point back");
                var nozzles = marker.Rest.Translation + (Vector3)flame.Particle.Offset;
                Assert.Equal(2, full.Count(f => Vector3.Distance(f, nozzles) < 0.02f));

                Assert.True(flame.Particle.Extras.MaxDistance > 0, "WeaponCore never plays it");
                Assert.InRange(flame.StartDelay + flame.Particle.Extras.MaxDuration, 0, Launch);
                var player = new Player(model, EventTriggers.PreFire, "muzzle_projectile_" + bay);
                for (var tick = 0; tick < Launch; tick++)
                {
                    if (tick >= flame.StartDelay)
                    {
                        Assert.True(model.Parts[Craft].Shown, "a flame without a drone");
                        var tail = Vector3.Transform(nozzles + new Vector3(0, 0, small[0].Length), model.World(Craft)).Z;
                        Assert.True(tail < 3.4f, $"tick {tick}: the flame ends at {tail:0.00} m, behind the room's back wall");
                    }
                    player.Tick();
                }
            }
        }

        // A trail piece gets entry (age / (delay + 1)) of Materials, round and round (WeaponCore RunAv.cs, 4da52ab): a list that ends in flight would fade the trail in again.
        [Theory, InlineData("Offense Marmot V2"), InlineData("Defense Marmot Mode")]
        public void The_smoke_trail_fades_in_once(string round)
        {
            var ammo = Defs.Ammo(round);
            var trails = ammo.AmmoGraphics.AdvancedLines.AdvTrails;
            var near = trails.Single(t => t.MinViewDistance == 0);
            for (var i = 0; i < near.Materials.Length; i++) Assert.Equal(i < 6 ? "MD_TrailStart_" + i : "WeaponTrail", near.Materials[i]);
            Assert.True(near.Materials.Length * (near.DelayBetweenSpawns + 1) > ammo.Trajectory.MaxLifeTime);
            var known = XDocument.Load(Path.Combine(BayModel.ModRoot(), "Content", "Data", "TransparentMaterials.sbc")).Descendants("SubtypeId").Select(e => e.Value).ToList();
            Assert.All(trails.SelectMany(t => t.Materials).Distinct(), name => Assert.Contains(name, known));
        }

        [Fact]
        public void All_three_drones_open_alike_and_early()
        {
            var model = new BayModel();
            var opened = new List<int[]>();
            for (var bay = 1; bay <= 3; bay++)
            {
                var player = new Player(model, EventTriggers.PreFire, "muzzle_projectile_" + bay);
                var turned = new List<double>();
                for (var tick = 0; tick < Launch; tick++)
                {
                    player.Tick();
                    turned.Add(Turned(model.Parts["wing_r"].Local, model.Parts["wing_r"].Rest));
                }
                opened.Add(new[] { turned.FindIndex(d => d > 1), turned.FindIndex(d => d > 165) });
                while (player.Tick()) { }
            }
            Assert.All(opened, o => Assert.Equal(opened[0], o));
            Assert.InRange(opened[0][0], 1, 20);
        }

        [Fact]
        public void Everything_is_back_in_place_before_the_next_launch()
        {
            var model = new BayModel();
            for (var launch = 0; launch < 150; launch++)
            {
                var player = new Player(model, EventTriggers.PreFire, "muzzle_projectile_" + (launch % 3 + 1));
                Assert.Equal(Launch + 2, player.Ticks);
                while (player.Tick()) { }
            }
            Assert.All(model.Parts, p => Assert.True(p.Value.Local.EqualsFast(ref p.Value.Rest, 0.001f), p.Key + " crept away from its place"));
        }

        [Fact]
        public void The_bay_is_ready_to_shoot_when_a_slide_ends()
        {
            Assert.InRange(3600 / Bay.HardPoint.Loading.RateOfFire, 1, Launch);
        }

        [Fact]
        public void Two_doors_and_three_drones_one_with_wings_are_all_that_moves()
        {
            Assert.Equal(new[] { "drone_1", "drone_2", "drone_3", "fin_l", "fin_r", "hangar_lower_door", "hangar_upper_door", "wing_l", "wing_r" },
                new BayModel().Parts.Keys.OrderBy(p => p, StringComparer.Ordinal));
        }

        [Fact]
        public void Every_animated_part_and_every_muzzle_is_in_the_models()
        {
            var model = new BayModel();
            Assert.All(Bay.Animations.AnimationSets.SelectMany(s => s.SubpartId), p => Assert.Contains(p, model.Parts.Keys));
            Assert.All(Bay.Assignments.Muzzles.Append(Bay.Assignments.Scope), m => Assert.Contains(m, model.Dummies.Keys));
        }

        [Fact]
        public void A_reload_shuts_the_doors_shows_new_drones_behind_them_and_opens_again()
        {
            var model = new BayModel();
            Play(model, EventTriggers.EmptyOnGameLoad);
            Assert.All(model.DroneParts(), p => Assert.False(p.Value.Shown, p.Key + " shows in an empty bay"));
            CheckDoors(model, 90, "in a new bay");

            var player = new Player(model, EventTriggers.Reloading, "Any");
            var shown = -1;
            for (var tick = 0; player.Tick(); tick++)
            {
                CheckSwing(model, tick);
                if (shown >= 0 || !model.Parts["drone_1"].Shown) continue;
                shown = tick;
                Assert.True(DoorDeg(model, "hangar_upper_door") < ShutDeg, "drones appear with the doors open");
            }
            Assert.True(shown > 0);
            Assert.All(model.DroneParts(), p => Assert.True(p.Value.Shown, p.Key + " is missing after a reload"));
            CheckDoors(model, 90, "after a reload");
            Assert.InRange(player.Ticks, 0, Bay.HardPoint.Loading.ReloadTime + 30);
        }

        [Fact]
        public void Switching_off_shuts_the_doors_and_switching_on_opens_them()
        {
            var model = new BayModel();
            for (var time = 0; time < 50; time++)
                foreach (var state in new[] { EventTriggers.TurnOff, EventTriggers.TurnOn })
                {
                    var player = new Player(model, state, "Any");
                    for (var tick = 0; player.Tick(); tick++) CheckSwing(model, tick);
                    CheckDoors(model, state == EventTriggers.TurnOn ? 90 : 0, "after " + state);
                }
        }

        // An empty bay starts to load the moment it has power, while its doors are still on their way open.
        [Theory, InlineData(0), InlineData(1), InlineData(30), InlineData(100)]
        public void Doors_told_to_open_and_to_load_at_once_never_swing_inward(int apart)
        {
            var model = new BayModel();
            Play(model, EventTriggers.TurnOff);
            var opening = new Player(model, EventTriggers.TurnOn, "Any");
            var loading = new Player(model, EventTriggers.Reloading, "Any");
            for (var tick = 0; tick < apart + loading.Ticks; tick++)
            {
                if (tick < opening.Ticks) opening.Tick();
                if (tick >= apart) loading.Tick();
                CheckSwing(model, tick);
            }
            CheckDoors(model, 90, "once loaded");
        }

        // WeaponCore plays WhileOn whenever power returns and tells nobody when it goes (EntityEvents.cs IsWorkingChanged at 4da52ab).
        [Fact]
        public void A_power_cut_leaves_the_doors_alone()
        {
            Assert.DoesNotContain(Bay.Animations.AnimationSets, s => s.EventMoveSets.ContainsKey(EventTriggers.WhileOn));
        }

        [Fact]
        public void Write_the_poses_for_the_clearance_check()
        {
            var path = Environment.GetEnvironmentVariable("BURROW_POSES");
            if (string.IsNullOrEmpty(path)) return;
            var text = new StringBuilder();
            var model = new BayModel();
            foreach (var bay in new[] { 1, 2, 3 })
            {
                var player = new Player(model, EventTriggers.PreFire, "muzzle_projectile_" + bay);
                var more = true;
                for (var tick = 0; more; tick++)
                {
                    more = player.Tick();
                    foreach (var part in model.Parts.Where(p => p.Value.Shown))
                        text.AppendLine(FormattableString.Invariant($"{bay} {tick} {part.Key} {Row(model.World(part.Key))}"));
                }
            }
            File.WriteAllText(path, text.ToString());
        }

        static void CheckDoors(BayModel model, double open, string when)
        {
            foreach (var door in new[] { "hangar_upper_door", "hangar_lower_door" })
                Assert.True(Math.Abs(DoorDeg(model, door) - open) < 0.05, $"{door} is open {DoorDeg(model, door):0.0} degrees {when}, not {open}");
        }

        static void CheckSwing(BayModel model, int tick)
        {
            foreach (var door in new[] { "hangar_upper_door", "hangar_lower_door" })
                Assert.True(DoorDeg(model, door) > -0.05 && DoorDeg(model, door) < 90.05, $"tick {tick}: {door} at {DoorDeg(model, door):0.0} degrees");
        }

        // Flat pictures that lie along the flame, root at the front: half as long as radius times thickness (Render.hlsl).
        static List<(Vector3 Root, double Length, double Width)> Flames(string effect) =>
            XDocument.Load(Path.Combine(BayModel.ModRoot(), "Content", "Data", "Particles", effect + ".sbc")).Descendants("ParticleGeneration").Select(flame =>
            {
                double Largest(string name) => Setting(flame, name).Descendants("ValueFloat").Max(Number);
                var half = Largest("Radius") * Largest("Thickness");
                var middle = Setting(flame, "Offset").Descendants().Where(e => e.Name.LocalName.Length == 1).Select(e => (float)Number(e)).ToArray();
                return (new Vector3(middle[0], middle[1], middle[2] - half), 2 * half, 2 * Largest("Radius"));
            }).ToList();

        static XElement Setting(XElement flame, string name) => flame.Descendants("Property").Single(p => (string)p.Attribute("Name") == name);

        static double Number(XElement value) => double.Parse(value.Value, CultureInfo.InvariantCulture);

        static List<double> Sprites(XElement flame, int fps, double seconds)
        {
            var keys = Setting(flame, "Particles per second").Descendants("Key").Select(k => new { Time = Number(k.Element("Time")), Rate = Number(k.Element("ValueFloat")) }).ToList();
            var born = new List<double>();
            var waiting = 0d;
            for (var frame = 1; frame <= seconds * fps; frame++)
            {
                var time = (double)frame / fps;
                var next = keys.FindIndex(k => k.Time > time);
                var rate = next < 0 ? keys.Last().Rate
                    : keys[next - 1].Rate + (keys[next].Rate - keys[next - 1].Rate) * (time - keys[next - 1].Time) / (keys[next].Time - keys[next - 1].Time);
                for (waiting += rate / fps; waiting >= 1; waiting--) born.Add(time);
            }
            return born;
        }

        static void Play(BayModel model, EventTriggers state)
        {
            var player = new Player(model, state, "Any");
            while (player.Tick()) { }
        }

        // Shut is 0, open 90, inward below 0. A shut door stands square to the block.
        static double DoorDeg(BayModel model, string door) =>
            MathHelper.ToDegrees(Math.Atan2(model.Parts[door].Local.M23, model.Parts[door].Local.M22)) * (door == "hangar_upper_door" ? 1 : -1);

        static double Turned(Matrix a, Matrix b)
        {
            var turn = a.GetOrientation() * Matrix.Transpose(b.GetOrientation());
            return MathHelper.ToDegrees(Math.Acos(Math.Max(-1, Math.Min(1, (turn.M11 + turn.M22 + turn.M33 - 1) / 2))));
        }

        static string Row(Matrix m) => FormattableString.Invariant(
            $"{m.M11} {m.M12} {m.M13} {m.M21} {m.M22} {m.M23} {m.M31} {m.M32} {m.M33} {m.M41} {m.M42} {m.M43}");

        sealed class Part
        {
            public string Parent;
            public Matrix Rest, Local;
            public bool Shown = true;
        }

        // The block's dummies and subparts, read from the .mwm files.
        sealed class BayModel
        {
            public readonly Dictionary<string, Matrix> Dummies = new Dictionary<string, Matrix>();
            public readonly Dictionary<string, Part> Parts = new Dictionary<string, Part>();

            public BayModel() { Read("GVK_BurrowDroneBay", null); }

            public IEnumerable<KeyValuePair<string, Part>> DroneParts() => Parts.Where(p => !p.Key.StartsWith("hangar"));

            public Matrix World(string part)
            {
                var place = Parts[part].Local;
                for (var parent = Parts[part].Parent; parent != null; parent = Parts[parent].Parent) place *= Parts[parent].Local;
                return place;
            }

            void Read(string model, string parent)
            {
                var importer = new MyModelImporter();
                importer.ImportData(Path.GetFullPath(Path.Combine(ModRoot(), "Content", "Models", "GVK_BurrowDroneBay", model + ".mwm")), new[] { "Dummies" });
                foreach (var dummy in (Dictionary<string, MyModelDummy>)importer.GetTagData()["Dummies"])
                {
                    if (parent == null) Dummies[dummy.Key] = dummy.Value.Matrix;
                    if (!dummy.Key.StartsWith("subpart_")) continue;
                    var name = dummy.Key.Substring("subpart_".Length);
                    Parts.Add(name, new Part { Parent = parent, Rest = dummy.Value.Matrix, Local = dummy.Value.Matrix });
                    Read(Path.GetFileName(((string)dummy.Value.CustomData["file"]).Replace('\\', '/')), name);
                }
            }

            public static string ModRoot()
            {
                var folder = AppContext.BaseDirectory;
                while (!File.Exists(Path.Combine(folder, "setk.ini"))) folder = Path.GetDirectoryName(folder) ?? throw new DirectoryNotFoundException("no setk.ini above the tests");
                return folder;
            }
        }

        // WeaponCore's animations for one event and muzzle, run side by side.
        sealed class Player
        {
            readonly List<Track> tracks = new List<Track>();
            int now;

            public int Ticks => tracks.Select(t => t.Delay + t.Steps.Count).DefaultIfEmpty(0).Max();

            public Player(BayModel model, EventTriggers state, string muzzle)
            {
                foreach (var set in Bay.Animations.AnimationSets.Where(s => s.EventMoveSets.ContainsKey(state) && (s.BarrelId == "Any" || s.BarrelId == muzzle)))
                    foreach (var name in set.SubpartId)
                    {
                        var part = model.Parts[name];
                        var steps = set.EventMoveSets[state].SelectMany(m => Steps(m, part.Rest.Translation)).ToList();
                        tracks.Add(new Track { Part = part, Delay = (int)set.AnimationDelays[state], Steps = steps });
                    }
            }

            public bool Tick()
            {
                foreach (var track in tracks)
                {
                    var step = now - track.Delay;
                    if (step >= 0 && step < track.Steps.Count) track.Steps[step](track.Part);
                }
                return ++now < Ticks;
            }

            static IEnumerable<Action<Part>> Steps(RelMove move, Vector3 hinge)
            {
                var ticks = (int)move.TicksToMove;
                if (move.MovementType == MoveType.Show || move.MovementType == MoveType.Hide)
                    return Enumerable.Repeat<Action<Part>>(p => p.Shown = move.MovementType == MoveType.Show, ticks);
                if (move.MovementType == MoveType.Delay)
                    return Enumerable.Repeat<Action<Part>>(p => { }, ticks);

                Assert.True(move.LinearPoints.Length == 0 || move.LinearPoints.Length == 1 && move.MovementType == MoveType.Linear, "this player knows straight, even slides only");
                var slide = move.LinearPoints.Select(p => new Vector3D(p.x, p.y, p.z)).FirstOrDefault() / ticks;
                var decays = move.MovementType == MoveType.ExpoDecay;
                double done = 0, angle = Angle(move.Rotation), rate = decays ? DecayRate(angle, ticks) : 0;
                var steps = new List<Action<Part>>();
                for (var j = 0; j < ticks; j++)
                {
                    var progress = j == ticks - 1 ? 1 : decays ? 1 - Settled(angle * Math.Pow(rate, j + 1)) / angle : (double)j / (ticks - 1);
                    var turn = Matrix.CreateTranslation(-hinge) * Turn(move.Rotation, progress - done) * Matrix.CreateTranslation(hinge);
                    done = progress;
                    steps.Add(p =>
                    {
                        p.Local.Translation += (Vector3)slide;
                        p.Local *= turn;
                    });
                }
                return steps;
            }

            static double Angle(XYZ turn)
            {
                var whole = Turn(turn, 1);
                return Math.Round(MathHelperD.ToDegrees(Math.Acos((whole.M11 + whole.M22 + whole.M33 - 1) / 2)), 2);
            }

            static double Settled(double left) => left < 0.001 ? 0 : left;

            static double DecayRate(double angle, int ticks)
            {
                var rate = 0d;
                do rate += 0.001; while (angle * Math.Pow(1 - rate, ticks) >= 0.001);
                return 1 - rate;
            }

            static Matrix Turn(XYZ degrees, double share) =>
                (Matrix)(MatrixD.CreateRotationX(MathHelperD.ToRadians(degrees.x * share)) * MatrixD.CreateRotationY(MathHelperD.ToRadians(degrees.y * share))
                    * MatrixD.CreateRotationZ(MathHelperD.ToRadians(degrees.z * share)));

            sealed class Track
            {
                public Part Part;
                public int Delay;
                public List<Action<Part>> Steps;
            }
        }
    }
}
