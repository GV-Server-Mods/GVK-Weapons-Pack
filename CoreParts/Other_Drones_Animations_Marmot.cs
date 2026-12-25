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
        // The drone slides out for BurrowLaunchTicks (the weapon's DelayUntilFire) and is hidden on the tick the flying one spawns on its spot.
        // Each part's launch also puts it back, so a bay switched off in mid launch is whole again.
        // tests/GVKWeapons.Tests/BurrowLaunch.cs plays all of this on the exported models.
        const int BurrowLaunchTicks = 72;
        const int BurrowSpeedUpTicks = 32;
        const double BurrowSlideLength = 14.0; // to the muzzles, where the drone would be on the tick of the shot
        const double BurrowSlideSpeed = BurrowSlideLength / (BurrowLaunchTicks - BurrowSpeedUpTicks / 2.0);
        const double BurrowSledRise = 0.07;
        const double BurrowWingFold = 166;
        const double BurrowStabilizerFold = 63;
        const int BurrowSledBackFrom = 34, BurrowSledBackTicks = 36;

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
                    }, "drone_1", "drone_2", "drone_3", "wing_r1", "wing_r2", "wing_r3", "wing_l1", "wing_l2", "wing_l3",
                       "fin_r1", "fin_r2", "fin_r3", "fin_l1", "fin_l2", "fin_l3"),
                    BurrowDoor("hangar_upper_door", 90),
                    BurrowDoor("hangar_lower_door", -90),
                    // The latch lets go before the doors part and springs back once they are clear of each other.
                    BurrowSet("Any", 30, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [TurnOn] = new[] { BurrowSwing(8, -25), BurrowWait(Delay, 6), BurrowSwing(6, 25) },
                        [TurnOff] = new[] { BurrowWait(Delay, 5), BurrowSwing(4, -25), BurrowWait(Delay, 61), BurrowSwing(6, 25) },
                        [Reloading] = new[] { BurrowWait(Delay, 5), BurrowSwing(4, -25), BurrowWait(Delay, 61), BurrowSwing(6, 25), BurrowWait(Delay, 404), BurrowSwing(8, -25), BurrowWait(Delay, 6), BurrowSwing(6, 25) },
                    }, "door_latch"),
                };
                for (var slot = 1; slot <= 3; slot++)
                {
                    var sledRun = slot == 1 ? 0.885 : 1.48;
                    Func<int, double> none = tick => 0;
                    Func<int, double> rise = tick => BurrowSledRise * BurrowEased(BurrowSlid(tick), sledRun - 0.28, 2.2);
                    Func<int, double> opened = tick => BurrowEased(BurrowSlid(tick), 5.2, 8.2);
                    Func<int, double> unfold = tick => BurrowWingFold * opened(tick);
                    Func<int, double> stand = tick => BurrowStabilizerFold * opened(tick);
                    Func<int, double> sled = tick => -Math.Min(BurrowSlid(tick), sledRun) * (1 - BurrowEased(tick, BurrowSledBackFrom, BurrowSledBackTicks));
                    sets.Add(BurrowLaunch(slot, "drone_" + slot, true, rise, tick => -BurrowSlid(tick), none));
                    sets.Add(BurrowLaunch(slot, "wing_r" + slot, true, none, none, tick => -unfold(tick)));
                    sets.Add(BurrowLaunch(slot, "wing_l" + slot, true, none, none, unfold));
                    sets.Add(BurrowLaunch(slot, "fin_r" + slot, true, none, none, stand));
                    sets.Add(BurrowLaunch(slot, "fin_l" + slot, true, none, none, tick => -stand(tick)));
                    sets.Add(BurrowLaunch(slot, "sled_" + slot, false, none, sled, none));
                }
                return new AnimationDef { AnimationSets = sets.ToArray() };
            }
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
        private PartAnimationSetDef BurrowLaunch(int slot, string part, bool leaves, Func<int, double> rise, Func<int, double> back, Func<int, double> turn)
        {
            var moves = new List<RelMove> { BurrowWait(leaves ? Show : Delay, 1) };
            uint still = 0;
            for (var tick = 1; tick <= BurrowLaunchTicks; tick++)
            {
                var last = tick == BurrowLaunchTicks;
                double dy = last ? 0 : rise(tick) - rise(tick - 1), dz = last ? 0 : back(tick) - back(tick - 1), da = last ? 0 : turn(tick) - turn(tick - 1);
                if (!last && dy == 0 && dz == 0 && da == 0)
                {
                    still++;
                    continue;
                }
                if (still > 0) moves.Add(BurrowWait(Delay, still));
                still = 0;
                moves.Add(last ? BurrowWait(leaves ? Hide : Delay, 1) : BurrowStep(dy, dz, da));
            }
            if (leaves) moves.Add(BurrowStep(rise(0) - rise(BurrowLaunchTicks - 1), back(0) - back(BurrowLaunchTicks - 1), turn(0) - turn(BurrowLaunchTicks - 1)));
            return BurrowSet("muzzle_projectile_" + slot, 0, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]> { [PreFire] = moves.ToArray() }, part);
        }

        // The doors stand open in the model, as a bay that is switched on has them. WhileOn plays again after every power cut, with nothing to shut them in between.
        private PartAnimationSetDef BurrowDoor(string part, double open)
        {
            return BurrowSet("Any", 30, new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
            {
                [TurnOn] = new[] { BurrowWait(Delay, 10), BurrowSwing(110, open) },
                [TurnOff] = new[] { BurrowSwing(120, -open) },
                [Reloading] = new[] { BurrowSwing(120, -open), BurrowWait(Delay, 370), BurrowSwing(110, open) },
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

        private RelMove BurrowStep(double up, double back, double turn)
        {
            return new RelMove
            {
                CenterEmpty = "",
                TicksToMove = 1,
                MovementType = Linear,
                LinearPoints = up == 0 && back == 0 ? new XYZ[0] : new[] { Transformation(0, up, back) },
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
