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
        // The Apollo (hub GVK-Settings#866): the charge glow on the new model's Emissive3 barrel rails and launch ring,
        // on the elevation subpart. The legacy ARYXRailgunTurret's old model has no Emissive3, so only its wind-up shows.
        private AnimationDef AryxRailgunAnims => new AnimationDef
        {
            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]
                {
                    new EventParticle
                    {
                        EmptyNames = Names("muzzle_projectile_1"),
                        MuzzleNames = Names("muzzle_projectile_1"),
                        StartDelay = 0,
                        LoopDelay = 0,
                        ForceStop = false,
                        Particle = new ParticleDef
                        {
                            Name = "Aryx_Railgun_windup_effect",
                            Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                            Extras = new ParticleOptionDef
                            {
                                Loop = true,
                                Restart = false,
                                MaxDistance = 1000,
                                MaxDuration = 120,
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
                    Colors: new[]
                    {
                        Color(red: 0f, green: 0f, blue: 0f, alpha: 1),
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                    },
                    IntensityFrom: 0,
                    IntensityTo: 4,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "TurnOff",
                    Colors: new[]
                    {
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                        Color(red: 0f, green: 0f, blue: 0f, alpha: 1),
                    },
                    IntensityFrom: 4,
                    IntensityTo: 0,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "PreFire",
                    Colors: new[]
                    {
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                        Color(red: 0.45f, green: 0.92f, blue: 1.0f, alpha: 1),
                    },
                    IntensityFrom: 4,
                    IntensityTo: 45,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: false,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "Firing",
                    Colors: new[]
                    {
                        Color(red: 0.65f, green: 0.96f, blue: 1.0f, alpha: 1),
                        Color(red: 0.02f, green: 0.06f, blue: 0.14f, alpha: 1),
                    },
                    IntensityFrom: 45,
                    IntensityTo: 0.5f,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: false,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "Reloading",
                    Colors: new[]
                    {
                        Color(red: 0.02f, green: 0.06f, blue: 0.14f, alpha: 1),
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                    },
                    IntensityFrom: 0.5f,
                    IntensityTo: 4,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "NoMagsToLoad",
                    Colors: new[]
                    {
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                        Color(red: 0.02f, green: 0.08f, blue: 0.18f, alpha: 1),
                    },
                    IntensityFrom: 4,
                    IntensityTo: 0.5f,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
            },
            AnimationSets = new[]
            {
                new PartAnimationSetDef()
                {
                    SubpartId = Names("MissileTurretBarrels"),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    TriggerOnce = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [TurnOn] = new[]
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
                        [TurnOff] = new[]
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
                        [PreFire] = new[]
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
                        [Firing] = new[]
                        {
                            new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 15,
                                MovementType = Delay,
                                EmissiveName = "Firing",
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
                        [Reloading] = new[]
                        {
                            new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 600,
                                MovementType = Delay,
                                EmissiveName = "Reloading",
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
                        [NoMagsToLoad] = new[]
                        {
                            new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 30,
                                MovementType = Delay,
                                EmissiveName = "NoMagsToLoad",
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
                    },
                },
            },
        };

        private AnimationDef ArtemisRailgunAnims => new AnimationDef
        {
            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]
                {
                    new EventParticle
                    {
                        EmptyNames = Names("muzzle_projectile_1"),
                        MuzzleNames = Names("muzzle_projectile_1"),
                        StartDelay = 0,
                        LoopDelay = 0,
                        ForceStop = false,
                        Particle = new ParticleDef
                        {
                            Name = "Aryx_Railgun_windup_effect",
                            Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                            Extras = new ParticleOptionDef
                            {
                                Loop = true,
                                Restart = false,
                                MaxDistance = 1000,
                                MaxDuration = 120,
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
                    Colors: new[]
                    {
                        Color(red: 0f, green: 0f, blue: 0f, alpha: 1),
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                    },
                    IntensityFrom: 0,
                    IntensityTo: 4,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "TurnOff",
                    Colors: new[]
                    {
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                        Color(red: 0f, green: 0f, blue: 0f, alpha: 1),
                    },
                    IntensityFrom: 4,
                    IntensityTo: 0,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "PreFire",
                    Colors: new[]
                    {
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                        Color(red: 0.45f, green: 0.92f, blue: 1.0f, alpha: 1),
                    },
                    IntensityFrom: 4,
                    IntensityTo: 45,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: false,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "Firing",
                    Colors: new[]
                    {
                        Color(red: 0.65f, green: 0.96f, blue: 1.0f, alpha: 1),
                        Color(red: 0.02f, green: 0.06f, blue: 0.14f, alpha: 1),
                    },
                    IntensityFrom: 45,
                    IntensityTo: 0.5f,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: false,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "Reloading",
                    Colors: new[]
                    {
                        Color(red: 0.02f, green: 0.06f, blue: 0.14f, alpha: 1),
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                    },
                    IntensityFrom: 0.5f,
                    IntensityTo: 4,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
                Emissive(
                    EmissiveName: "NoMagsToLoad",
                    Colors: new[]
                    {
                        Color(red: 0.05f, green: 0.35f, blue: 0.90f, alpha: 1),
                        Color(red: 0.02f, green: 0.08f, blue: 0.18f, alpha: 1),
                    },
                    IntensityFrom: 4,
                    IntensityTo: 0.5f,
                    CycleEmissiveParts: false,
                    LeavePreviousOn: true,
                    EmissivePartNames: new[] { "Emissive3" }),
            },
            AnimationSets = new[]
            {
                new PartAnimationSetDef()
                {
                    SubpartId = Names("None"),
                    BarrelId = "Any",
                    StartupFireDelay = 0,
                    AnimationDelays = Delays(FiringDelay: 0, ReloadingDelay: 0, OverheatedDelay: 0, TrackingDelay: 0, LockedDelay: 0, OnDelay: 0, OffDelay: 0, BurstReloadDelay: 0, OutOfAmmoDelay: 0, PreFireDelay: 0),
                    Reverse = Events(),
                    TriggerOnce = Events(),
                    Loop = Events(),
                    ResetEmissives = Events(),
                    EventMoveSets = new Dictionary<PartAnimationSetDef.EventTriggers, RelMove[]>
                    {
                        [TurnOn] = new[]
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
                        [TurnOff] = new[]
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
                        [PreFire] = new[]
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
                        [Firing] = new[]
                        {
                            new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 15,
                                MovementType = Delay,
                                EmissiveName = "Firing",
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
                        [Reloading] = new[]
                        {
                            new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 600,
                                MovementType = Delay,
                                EmissiveName = "Reloading",
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
                        [NoMagsToLoad] = new[]
                        {
                            new RelMove
                            {
                                CenterEmpty = "",
                                TicksToMove = 30,
                                MovementType = Delay,
                                EmissiveName = "NoMagsToLoad",
                                LinearPoints = new XYZ[0],
                                Rotation = Transformation(0, 0, 0),
                                RotAroundCenter = Transformation(0, 0, 0),
                            },
                        },
                    },
                },
            },
        };

        private AnimationDef SmallRailgunAnimation => new AnimationDef
        {
            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]{
				   new EventParticle
				   {
					   EmptyNames = Names("barrel_001"),
					   MuzzleNames = Names("barrel_001"),
					   StartDelay = 0,
					   LoopDelay = 0,
					   ForceStop = false,
					   Particle = new ParticleDef
					   {
						   Name = "Muzzle_Flash_RailgunSmall2",
						   Color = Color(red: 25, green: 25, blue: 25, alpha: 1),
						   Extras = new ParticleOptionDef
						   {
							   Loop = false,
							   Restart = false,
							   MaxDistance = 1000,
							   MaxDuration = 30,
							   Scale = 1,
						    }
					    }
				    },
			    },
            },

        };
    }
}