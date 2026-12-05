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
        private AnimationDef AryxSmallHangarAnimations => new AnimationDef
        {

            AnimationSets = new[]
            {
				#region Barrels Animations
                new PartAnimationSetDef()
                {
                    SubpartId = Names("drone_1","drone_2","drone_3"),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 30, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    TriggerOnce = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
						[EmptyOnGameLoad] =
							new[]
							{
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 1,
									MovementType = Hide,
									LinearPoints = new XYZ[0],
									Rotation = Transformation(0, 0, 0),
									RotAroundCenter = Transformation(0, 0, 0),
								},
							},
						[Reloading] =
							new[]
							{
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 300,
									MovementType = Delay,
									LinearPoints = new XYZ[0],
									Rotation = Transformation(0, 0, 0),
									RotAroundCenter = Transformation(0, 0, 0),
								},
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 1,
									MovementType = Show,
									LinearPoints = new XYZ[0],
									Rotation = Transformation(0, 0, 0),
									RotAroundCenter = Transformation(0, 0, 0),
								},
							},
                    }
                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("hangar_upper_door"),
                    BarrelId = "muzzle_projectile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 30, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    TriggerOnce = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [WhileOn] =
                            new[]
                            {
                                new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 120,
                                    MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        [TurnOff] =
                            new[]
                            {
                                new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 120,
                                    MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(-90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
						[Reloading] =
							new[]
							{
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 120,
									MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(-90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
								},
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 360,
									MovementType = Delay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(-90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
								},
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 120,
									MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
								},
							},
                    }
                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("hangar_lower_door"),
                    BarrelId = "muzzle_projectile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 30, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    TriggerOnce = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [WhileOn] =
                            new[]
                            {
                                new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 120,
                                    MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(-90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        [TurnOff] =
                            new[]
                            {
                                new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 120,
                                    MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
						[Reloading] =
							new[]
							{
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 120,
									MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
								},
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 360,
									MovementType = Delay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(-90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
								},
								new RelMove
								{
									CenterEmpty = "",
									TicksToMove = 120,
									MovementType = ExpoDecay,
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(-90, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
								},
							},
                    }
                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("drone_1"),
                    BarrelId = "muzzle_projectile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 30, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 30, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    TriggerOnce = Events(),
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
                                        Transformation(0f, 0, 1f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                    }
                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("drone_2"),
                    BarrelId = "muzzle_projectile_2",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 30, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 30, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    TriggerOnce = Events(),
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
                                        Transformation(0f, 0, 1f),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                    }
                },
                new PartAnimationSetDef()
                {
                    SubpartId = Names("drone_3"),
                    BarrelId = "muzzle_projectile_3",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 30, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 30, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(Firing),
                    TriggerOnce = Events(PreFire,Firing,StopFiring),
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
                                        Transformation(0f, 0, 1f),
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
