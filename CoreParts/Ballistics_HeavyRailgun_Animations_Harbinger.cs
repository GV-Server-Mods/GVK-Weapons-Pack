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
        
        private AnimationDef Harbinger_Emissive => new AnimationDef
        {
            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]{
				    new EventParticle
				    {
					    EmptyNames = Names("muzzle_missile_1"),
					    MuzzleNames = Names("muzzle_missile_1"),
					    StartDelay = 0,
					    LoopDelay = 0,
					    ForceStop = false,
					    Particle = new ParticleDef
					    {
						    Name = "MD_Harbinger_Muzzle_Flash",
						    Extras = new ParticleOptionDef
						    {
							   Loop = false,
							   Restart = false,
							   MaxDistance = 3000,
							   MaxDuration = 360,
							   Scale = 1,
						    }
					    }
				    },
			    },
            },

            Emissives = new[]
            {
                Emissive(
                    EmissiveName: "TurnOn",
                    Colors: new []
                    {
                        Color(red:0f, green: 0f, blue:0f, alpha: 1),
                        Color(red:.035f, green: .025f, blue:.075f, alpha: 1), //(red: .3137255f, green: .2901961f, blue: 1.0f, alpha: 100)
                    },
                    IntensityFrom:0,
                    IntensityTo:100,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new []
                    {
                      "Emissive3"
                    }),
                Emissive(
                    EmissiveName: "TurnOff",
                    Colors: new []
                    {
                        Color(red:.035f, green: .025f, blue:.075f, alpha: 1), //(red: .3137255f, green: .2901961f, blue: 1.0f, alpha: 100)
                        Color(red:0f, green: 0f, blue:0f, alpha: 1),
                    },
                    IntensityFrom:100,
                    IntensityTo:0,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new []
                    {
                        "Emissive3"
                    }),
                Emissive(
                    EmissiveName: "PreFire",
                    Colors: new []
                    {
                        Color(red:.035f, green: .025f, blue:.075f, alpha: 1),
                        Color(red:.35f, green: .35f, blue: 0f, alpha: 1),
                    },
                    IntensityFrom:100,
                    IntensityTo:1000,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: false,
                    EmissivePartNames: new []
                    {
                        "Emissive3"
                    }),
                Emissive(
                    EmissiveName: "Firing",
                    Colors: new []
                    {
                        Color(red:.35f, green: .35f, blue: 0f, alpha: 1),
                        Color(red:.035f, green: 0f, blue: 0f, alpha: 1),
                    },
                    IntensityFrom:1000,
                    IntensityTo:1,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: false,
                    EmissivePartNames: new []
                    {
                        "Emissive3"
                    }),
                Emissive(
                    EmissiveName: "Reloading",
                    Colors: new []
                    {
                        Color(red:.035f, green: 0f, blue: 0f, alpha: 1),
                        Color(red:.035f, green: .025f, blue:.075f, alpha: 1),
                    },
                    IntensityFrom:1,
                    IntensityTo:100,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new []
                    {
                        "Emissive3"
                    }),

            },
            AnimationSets = new[]
            {
				new PartAnimationSetDef()
                {
                    SubpartId = Names("harbinger_short_thin_elevation_emissive"),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay : 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    TriggerOnce = Events(),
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
                                    TicksToMove = 60,
                                    MovementType = Delay,
                                    EmissiveName = "TurnOn",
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
                                    MovementType = Delay,
                                    EmissiveName = "Firing",
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                        [PreFire] =
                            new[]
                            {
                                new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 120,
                                    MovementType = Delay,
                                    EmissiveName = "PreFire",
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },

                        [TurnOff] =
                            new[]
                            {
                                new RelMove
                                {
                                    CenterEmpty = "",
                                    TicksToMove = 60,
                                    MovementType = Delay,
                                    EmissiveName = "TurnOff",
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
                                    TicksToMove = 360,
                                    MovementType = Delay,
                                    EmissiveName = "Reloading",
                                    LinearPoints = new XYZ[0],
                                    Rotation = Transformation(0, 0, 0),
                                    RotAroundCenter = Transformation(0, 0, 0),
                                },
                            },
                    }
                },
                
				
			}
		};
	
    }
}
