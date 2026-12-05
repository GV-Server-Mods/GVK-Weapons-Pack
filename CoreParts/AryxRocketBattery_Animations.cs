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
        private AnimationDef AryxHydraAnims => new AnimationDef
        {

            AnimationSets = new[]
            {
				#region Barrels Animations

                new PartAnimationSetDef()
                {
                    SubpartId = Names("rocket_1"),
                    BarrelId = "muzzle_projectile_1",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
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
									TicksToMove = 400,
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
									TicksToMove = 30,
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
                    SubpartId = Names("rocket_2"),
                    BarrelId = "muzzle_projectile_2",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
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
									TicksToMove = 400,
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
									TicksToMove = 30,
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
                    SubpartId = Names("rocket_3"),
                    BarrelId = "muzzle_projectile_3",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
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
									TicksToMove = 400,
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
									TicksToMove = 30,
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
                    SubpartId = Names("rocket_4"),
                    BarrelId = "muzzle_projectile_4",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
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
									TicksToMove = 400,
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
									TicksToMove = 30,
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
                    SubpartId = Names("rocket_5"),
                    BarrelId = "muzzle_projectile_5",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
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
									TicksToMove = 400,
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
									TicksToMove = 30,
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
                    SubpartId = Names("rocket_6"),
                    BarrelId = "muzzle_projectile_6",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    Loop = Events(),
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
									TicksToMove = 400,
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
									TicksToMove = 30,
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


                #endregion
            }

        };
    }
}
