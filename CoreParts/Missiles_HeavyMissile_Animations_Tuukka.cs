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
        private AnimationDef missileBattery01anim => new AnimationDef
        {

            AnimationSets = new[]
            {
				#region Barrels Animations

				new PartAnimationSetDef()
                {
                    SubpartId = Names
					(
					//Pod 1
					"mediumMissile01_model1", "mediumMissile01_model2", "mediumMissile01_model3", "mediumMissile01_model4", "mediumMissile01_model5", "mediumMissile01_model6", "mediumMissile01_model7", "mediumMissile01_model8", "mediumMissile01_model9", "mediumMissile01_model10", 
					"mediumMissile01_model11", "mediumMissile01_model12", "mediumMissile01_model13", "mediumMissile01_model14", "mediumMissile01_model15", "mediumMissile01_model16", "mediumMissile01_model17", "mediumMissile01_model18", "mediumMissile01_model19"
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
								TicksToMove = 1,
								MovementType = Linear,
								LinearPoints = new[]
								{
									Transformation(0, 0, 1f),
								},
								Rotation = Transformation(0, 0, 0),
								RotAroundCenter = Transformation(0, 0, 0),
							},
							new RelMove
							{
								CenterEmpty = "",
								TicksToMove = 600,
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
								LinearPoints = new[]
								{
									Transformation(0, 0, 0),
								},
								Rotation = Transformation(0, 0, 0),
								RotAroundCenter = Transformation(0, 0, 0),
							},
							new RelMove
							{
								CenterEmpty = "",
								TicksToMove = 180,
								MovementType = Linear,
								LinearPoints = new[]
								{
									Transformation(0, 0, -1f),
								},
								Rotation = Transformation(0, 0, 0),
								RotAroundCenter = Transformation(0, 0, 0),
							},
                        },
					}
				},

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model1"),
                    BarrelId = "muzzle_projectile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model2"),
                    BarrelId = "muzzle_projectile_2",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model3"),
                    BarrelId = "muzzle_projectile_3",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model4"),
                    BarrelId = "muzzle_projectile_4",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model5"),
                    BarrelId = "muzzle_projectile_5",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },   

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model6"),
                    BarrelId = "muzzle_projectile_6",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model7"),
                    BarrelId = "muzzle_projectile_7",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model8"),
                    BarrelId = "muzzle_projectile_8",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model9"),
                    BarrelId = "muzzle_projectile_9",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },                

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model10"),
                    BarrelId = "muzzle_projectile_10",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model11"),
                    BarrelId = "muzzle_projectile_11",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model12"),
                    BarrelId = "muzzle_projectile_12",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },                                

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model13"),
                    BarrelId = "muzzle_projectile_13",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model14"),
                    BarrelId = "muzzle_projectile_14",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },                

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model15"),
                    BarrelId = "muzzle_projectile_15",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model16"),
                    BarrelId = "muzzle_projectile_16",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model17"),
                    BarrelId = "muzzle_projectile_17",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model18"),
                    BarrelId = "muzzle_projectile_18",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
                                    },
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        
                    }
                },

                new PartAnimationSetDef()
                {
                    SubpartId = Names("mediumMissile01_model19"),
                    BarrelId = "muzzle_projectile_19",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0, StopFiringDelay: 0, StopTrackingDelay:0, InitDelay:0),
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
                                        Transformation(0, 0, 0),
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
