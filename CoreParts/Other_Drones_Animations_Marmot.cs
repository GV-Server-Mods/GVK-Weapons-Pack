using System;
using System.Collections.Generic;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AnimationDef;
using static Scripts.Structure.WeaponDefinition.AnimationDef.PartAnimationSetDef.EventTriggers;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove.MoveType;
namespace Scripts
{
    partial class Parts
    {
        // Only the first drone has wings that move. It leaves first; for each later launch it takes the parked drone's place, hidden until it stands there.
        // It slides out for BurrowLaunchTicks (the weapon's DelayUntilFire), is hidden on the tick the flying one spawns on its spot, and goes back.
        // tests/GVKWeapons.Tests/BurrowLaunch.cs plays all of this on the exported models.
        const int BurrowLaunchTicks = 72;
        const int BurrowSpeedUpTicks = 32;
        const double BurrowSlideLength = 14.0; // to the muzzles, where the drone would be on the tick of the shot
        const double BurrowSlideSpeed = BurrowSlideLength / (BurrowLaunchTicks - BurrowSpeedUpTicks / 2.0);
        const int BurrowOpenAt = 16; // the wings cut through the doorway's edge and the upper door for a moment (owner: "Don't care")
        const int BurrowOpenTicks = 33;
        const int BurrowFlamesAt = 23; // sooner, and they reach through the bay's back wall
        const double BurrowRise = 0.07;
        const double BurrowWingFold = 166;
        const double BurrowStabilizerFold = 63;

        private AnimationDef AryxSmallHangarAnimations
        {
            get
            {
                var sets = new List<PartAnimationSetDef>
                {
                    BurrowSet("Any", 0, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [EmptyOnGameLoad] = new[] { BurrowWait(Hide, 1) },
                        [Reloading] = new[] { BurrowWait(Delay, 300), BurrowWait(Show, 1) },
                    }, "drone_1", "wing_r", "wing_l", "fin_r", "fin_l", "drone_2", "drone_3"),
                    BurrowDoor("hangar_upper_door", 90),
                    BurrowDoor("hangar_lower_door", -90),
                };
                var own = Transformation(0, 0, 0);
                Func<int, double> none = tick => 0;
                for (var slot = 1; slot <= 3; slot++)
                {
                    var place = slot == 1 ? own : Transformation(slot == 2 ? -1.75 : 1.75, -0.85, 0);
                    var riseFrom = slot == 1 ? 0.605 : 1.2;
                    Func<int, double> rise = tick => BurrowRise * BurrowEased(BurrowSlid(tick), riseFrom, 2.2);
                    Func<int, double> opened = tick => BurrowEased(tick, BurrowOpenAt, BurrowOpenTicks);
                    sets.Add(BurrowLaunch(slot, "drone_1", place, rise, tick => -BurrowSlid(tick), none));
                    sets.Add(BurrowLaunch(slot, "wing_r", own, none, none, tick => -BurrowWingFold * opened(tick)));
                    sets.Add(BurrowLaunch(slot, "wing_l", own, none, none, tick => BurrowWingFold * opened(tick)));
                    sets.Add(BurrowLaunch(slot, "fin_r", own, none, none, tick => BurrowStabilizerFold * opened(tick)));
                    sets.Add(BurrowLaunch(slot, "fin_l", own, none, none, tick => -BurrowStabilizerFold * opened(tick)));
                    if (slot == 1) continue;
                    sets.Add(BurrowSet("muzzle_projectile_" + slot, 0, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [PreFire] = new[] { BurrowWait(Delay, 1), BurrowWait(Hide, 1) },
                    }, "drone_" + slot));
                }
                // Played at every launch, whichever the muzzle, and put out at the shot. The wings' hinges are the only markers on the drone to hang a flame on.
                var flames = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
                {
                    [PreFire] = new[] { BurrowFlame("subpart_wing_r", -0.853), BurrowFlame("subpart_wing_l", 0.853) },
                };
                return new AnimationDef { AnimationSets = sets.ToArray(), EventParticles = flames };
            }
        }

        private EventParticle BurrowFlame(string hinge, double toNozzles)
        {
            return new EventParticle
            {
                EmptyNames = Names(hinge),
                MuzzleNames = Names("Any"),
                StartDelay = BurrowFlamesAt,
                Particle = new ParticleDef
                {
                    Name = "MD_MarmotSlideFlame",
                    Offset = Vector(x: toNozzles, y: -0.08, z: 2.016),
                    Extras = new ParticleOptionDef
                    {
                        Scale = 1,
                        MaxDistance = 1500,
                        MaxDuration = BurrowLaunchTicks - BurrowFlamesAt,
                    },
                },
            };
        }

        // How far out the drone is: it speeds up steadily, then holds its speed.
        private static double BurrowSlid(int tick)
        {
            return tick < BurrowSpeedUpTicks ? BurrowSlideSpeed * tick * tick / (2 * BurrowSpeedUpTicks) : BurrowSlideSpeed * (tick - BurrowSpeedUpTicks / 2.0);
        }

        private static double BurrowEased(double value, double start, double length)
        {
            var t = Math.Min(1, Math.Max(0, (value - start) / length));
            return t * t * (3 - 2 * t);
        }

        // One move a tick: WeaponCore's exponential moves jump off, and its linear turns stand still on their first tick.
        // The next launch may begin on the tick this one hides the drone; moves add up, so its return on the tick after does no harm.
        private PartAnimationSetDef BurrowLaunch(int slot, string part, XYZ place, Func<int, double> rise, Func<int, double> back, Func<int, double> turn)
        {
            const int end = BurrowLaunchTicks - 1;
            var moves = new List<RelMove> { BurrowStep(place.x, place.y, place.z, 0), BurrowWait(Show, 1) };
            uint still = 0;
            for (var tick = 2; tick <= end; tick++)
            {
                var from = tick == 2 ? 0 : tick - 1;
                double dy = rise(tick) - rise(from), dz = back(tick) - back(from), da = turn(tick) - turn(from);
                if (dy == 0 && dz == 0 && da == 0)
                {
                    still++;
                    continue;
                }
                if (still > 0) moves.Add(BurrowWait(Delay, still));
                still = 0;
                moves.Add(BurrowStep(0, dy, dz, da));
            }
            if (still > 0) moves.Add(BurrowWait(Delay, still));
            moves.Add(BurrowWait(Hide, 1));
            moves.Add(BurrowStep(-place.x, rise(0) - rise(end) - place.y, back(0) - back(end) - place.z, turn(0) - turn(end)));
            return BurrowSet("muzzle_projectile_" + slot, 0, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]> { [PreFire] = moves.ToArray() }, part);
        }

        // The doors stand open in the model, as a bay that is switched on has them. WhileOn plays again after every power cut, with nothing to shut them in between.
        private PartAnimationSetDef BurrowDoor(string part, double open)
        {
            return BurrowSet("Any", 30, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
            {
                [TurnOn] = new[] { BurrowSwing(110, open) },
                [TurnOff] = new[] { BurrowSwing(90, -open) },
                [Reloading] = new[] { BurrowSwing(90, -open), BurrowWait(Delay, 400), BurrowSwing(110, open) },
            }, part);
        }

        private PartAnimationSetDef BurrowSet(string barrel, uint reloadDelay, Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]> moves, params string[] parts)
        {
            return new PartAnimationSetDef
            {
                SubpartId = parts,
                BarrelId = barrel,
                AnimationDelays = Delays(ReloadingDelay: reloadDelay),
                Reverse = Events(),
                Loop = Events(),
                TriggerOnce = Events(),
                EventMoveSets = moves,
            };
        }

        private RelMove BurrowStep(double right, double up, double back, double turn)
        {
            if (right == 0 && up == 0 && back == 0 && turn == 0) return BurrowWait(Delay, 1);
            return new RelMove
            {
                CenterEmpty = "",
                TicksToMove = 1,
                MovementType = Linear,
                LinearPoints = right == 0 && up == 0 && back == 0 ? new XYZ[0] : new[] { Transformation(right, up, back) },
                Rotation = Transformation(0, 0, turn),
                RotAroundCenter = Transformation(0, 0, 0),
            };
        }

        private RelMove BurrowSwing(uint ticks, double degrees)
        {
            return new RelMove
            {
                CenterEmpty = "",
                TicksToMove = ticks,
                MovementType = ExpoDecay,
                LinearPoints = new XYZ[0],
                Rotation = Transformation(degrees, 0, 0),
                RotAroundCenter = Transformation(0, 0, 0),
            };
        }

        private RelMove BurrowWait(MoveType type, uint ticks)
        {
            return new RelMove
            {
                CenterEmpty = "",
                TicksToMove = ticks,
                MovementType = type,
                LinearPoints = new XYZ[0],
                Rotation = Transformation(0, 0, 0),
                RotAroundCenter = Transformation(0, 0, 0),
            };
        }
    }
}
