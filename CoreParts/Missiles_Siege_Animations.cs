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
        private AnimationDef AryxMissileBatteryAnims => new AnimationDef
        {
            //TODO: Set up missile bay doors (flip open when firing).


            AnimationSets = new[]
            {
				#region Barrels Animations

                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_1"),
                    BarrelId = "muzzle_missile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },


                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_2"),
                    BarrelId = "muzzle_missile_2",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },


                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_3"),
                    BarrelId = "muzzle_missile_3",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },                


                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_4"),
                    BarrelId = "muzzle_missile_4",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_5"),
                    BarrelId = "muzzle_missile_5",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_6"),
                    BarrelId = "muzzle_missile_6",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_7"),
                    BarrelId = "muzzle_missile_7",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                    }

                },


                new PartAnimationSetDef()
                {
                    SubpartId = Names("missile_8"),
                    BarrelId = "muzzle_missile_8",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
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
                                    TicksToMove = 1,
                                    MovementType = Hide,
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
                                    TicksToMove = 600,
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
                                    TicksToMove = 1,
                                    MovementType = Show,
                                    LinearPoints = new[]
                                    {
                                        Transformation(0f, 0, 0f),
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
