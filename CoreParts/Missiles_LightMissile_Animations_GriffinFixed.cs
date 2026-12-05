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
        

        private AnimationDef GVK_GriffinMissileLauncher_Animation => new AnimationDef
        {
            AnimationSets = new[]
            {
				#region EmptyOnGameLoad
				new PartAnimationSetDef()
                {
                    SubpartId = Names
					(
					//Pod 1
					"Missile_1", "Missile_2", "Missile_3", "Missile_4", "Missile_5", "Missile_6", "Missile_7", "Missile_8", "Missile_9",
					//Pod 2
					"Missile_10", "Missile_11", "Missile_12", "Missile_13", "Missile_14", "Missile_15", "Missile_16", "Missile_17", "Missile_18",
					//Pod 3
					"Missile_19", "Missile_20", "Missile_21", "Missile_22", "Missile_23", "Missile_24", "Missile_25", "Missile_26", "Missile_27",
					//Pod 4
					"Missile_28", "Missile_29", "Missile_30", "Missile_31", "Missile_32", "Missile_33", "Missile_34", "Missile_35", "Missile_36",
					//Pod 5
					"Missile_37", "Missile_38", "Missile_39", "Missile_40", "Missile_41", "Missile_42", "Missile_43", "Missile_44", "Missile_45",
					//Pod 6
					"Missile_46", "Missile_47", "Missile_48", "Missile_49", "Missile_50", "Missile_51", "Missile_52", "Missile_53", "Missile_54"
					),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
				#endregion
				
				#region Hide Missile
				
				//Pod 1
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_1"),
                    BarrelId = "muzzle_missile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_2"),
                    BarrelId = "muzzle_missile_2",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_3"),
                    BarrelId = "muzzle_missile_3",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_4"),
                    BarrelId = "muzzle_missile_4",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_5"),
                    BarrelId = "muzzle_missile_5",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_6"),
                    BarrelId = "muzzle_missile_6",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_7"),
                    BarrelId = "muzzle_missile_7",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_8"),
                    BarrelId = "muzzle_missile_8",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_9"),
                    BarrelId = "muzzle_missile_9",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				//Pod 2
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_10"),
                    BarrelId = "muzzle_missile_10",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_11"),
                    BarrelId = "muzzle_missile_11",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_12"),
                    BarrelId = "muzzle_missile_12",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_13"),
                    BarrelId = "muzzle_missile_13",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_14"),
                    BarrelId = "muzzle_missile_14",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_15"),
                    BarrelId = "muzzle_missile_15",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_16"),
                    BarrelId = "muzzle_missile_16",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_17"),
                    BarrelId = "muzzle_missile_17",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_18"),
                    BarrelId = "muzzle_missile_18",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				//Pod 3
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_19"),
                    BarrelId = "muzzle_missile_19",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_20"),
                    BarrelId = "muzzle_missile_20",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_21"),
                    BarrelId = "muzzle_missile_21",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_22"),
                    BarrelId = "muzzle_missile_22",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_23"),
                    BarrelId = "muzzle_missile_23",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_24"),
                    BarrelId = "muzzle_missile_24",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_25"),
                    BarrelId = "muzzle_missile_25",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_26"),
                    BarrelId = "muzzle_missile_26",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_27"),
                    BarrelId = "muzzle_missile_27",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				//Pod 4
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_28"),
                    BarrelId = "muzzle_missile_28",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_29"),
                    BarrelId = "muzzle_missile_29",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_30"),
                    BarrelId = "muzzle_missile_30",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_31"),
                    BarrelId = "muzzle_missile_31",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_32"),
                    BarrelId = "muzzle_missile_32",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_33"),
                    BarrelId = "muzzle_missile_33",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_34"),
                    BarrelId = "muzzle_missile_34",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_35"),
                    BarrelId = "muzzle_missile_35",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_36"),
                    BarrelId = "muzzle_missile_36",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				//Pod 5
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_37"),
                    BarrelId = "muzzle_missile_37",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_38"),
                    BarrelId = "muzzle_missile_38",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_39"),
                    BarrelId = "muzzle_missile_39",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_40"),
                    BarrelId = "muzzle_missile_40",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_41"),
                    BarrelId = "muzzle_missile_41",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_42"),
                    BarrelId = "muzzle_missile_42",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_43"),
                    BarrelId = "muzzle_missile_43",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_44"),
                    BarrelId = "muzzle_missile_44",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_45"),
                    BarrelId = "muzzle_missile_45",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				//Pod 6
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_46"),
                    BarrelId = "muzzle_missile_46",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_47"),
                    BarrelId = "muzzle_missile_47",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_48"),
                    BarrelId = "muzzle_missile_48",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_49"),
                    BarrelId = "muzzle_missile_49",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_50"),
                    BarrelId = "muzzle_missile_50",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_51"),
                    BarrelId = "muzzle_missile_51",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_52"),
                    BarrelId = "muzzle_missile_52",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_53"),
                    BarrelId = "muzzle_missile_53",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Missile_54"),
                    BarrelId = "muzzle_missile_54",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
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
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				#endregion
				
				#region Moving Parts
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Hatch_1", "Hatch_2", "Hatch_3"),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        
                        [TurnOn] =
                        new[]
                        {
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 39,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
						
						[TurnOff] =
                        new[]
                        {
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 42,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(-103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },	
						[Reloading] =
                        new[]
                        {
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 42,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(-103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 800,
                                MovementType = Delay,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 39,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
					}
				},
				new PartAnimationSetDef()
                {
                    SubpartId = Names("Hatch_4", "Hatch_5", "Hatch_6"),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        
                        [TurnOn] =
                        new[]
                        {
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 41,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(-103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
						
						[TurnOff] =
                        new[]
                        {
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 40,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
						[Reloading] =
                        new[]
                        {
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 40,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(103, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 800,
                                MovementType = Delay,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
							new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 43,
                                MovementType = Linear,
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(-103, 0, 0),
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
