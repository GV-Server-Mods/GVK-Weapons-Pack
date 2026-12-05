using System.Collections.Generic;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AnimationDef;
using static Scripts.Structure.WeaponDefinition.AnimationDef.PartAnimationSetDef.EventTriggers;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove.MoveType;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove;
namespace Scripts
{
    partial class Parts
    {
        private AnimationDef AryxHurricaneAnims => new AnimationDef
        {

            AnimationSets = new[]
            {
				#region Barrels Animations
                new PartAnimationSetDef()
                {
                    SubpartId = Names("salvo_barrel_1"),
                    BarrelId = "muzzle_projectile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {

                        [Firing] =
                            new[]
                            {

                               new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 5,
                                    MovementType = ExpoDecay,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 2f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                               new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 5,
                                    MovementType = Delay,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                               new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 70,
                                    MovementType = Linear,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, -2f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                    }
                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("salvo_barrel_2"),
                    BarrelId = "muzzle_projectile_2",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {

                        [Firing] =
                            new[]
                            {

                               new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 5,
                                    MovementType = ExpoDecay,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 2f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                               new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 5,
                                    MovementType = Delay,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                               new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 70,
                                    MovementType = Linear,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, -2f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                    }
                },
                #endregion
            }
        };
    }
}