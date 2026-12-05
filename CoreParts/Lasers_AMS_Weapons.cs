using VRageMath;
using System.Collections.Generic;
using static Scripts.Structure;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.ModelAssignmentsDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.Prediction;
using static Scripts.Structure.WeaponDefinition.TargetingDef.BlockTypes;
using static Scripts.Structure.WeaponDefinition.TargetingDef.Threat;
using static Scripts.Structure.WeaponDefinition.TargetingDef;
using static Scripts.Structure.WeaponDefinition.TargetingDef.CommunicationDef.Comms;
using static Scripts.Structure.WeaponDefinition.TargetingDef.CommunicationDef.SecurityMode;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef.HardwareType;

namespace Scripts 
{   
    partial class Parts 
	{
        WeaponDefinition MA_PDT => new WeaponDefinition 
		{	
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef 
					{
                        SubtypeId = "MA_PDT",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds" 
					},
				    new MountPointDef 
					{
                        SubtypeId = "MA_PDT_sm",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef 
					{
                        SubtypeId = "MA_PDT_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds" 
					},
				    new MountPointDef 
					{
                        SubtypeId = "MA_PDT_sm_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },
                Muzzles = new []
                {
                    "muzzle_missile_001",
                },
            },
			Targeting = new TargetingDef
			{
				Threats = new[]
				{
					Projectiles,
				},
				SubSystems = new[] 
				{
					Offense, Jumping, Utility, Power, Thrust, Production,
				},
				ClosestFirst = true,
				IgnoreDumbProjectiles = true,
                LockedSmartOnly = false,
				MinimumDiameter = 0,
				MaximumDiameter = 0,
				MaxTargetDistance = 2000,
				MinTargetDistance = 0,
				TopTargets = 0,
				CycleTargets = 0,
				TopBlocks = 0,
				CycleBlocks = 0,
				StopTrackingSpeed = 2000,
				AllowSwitchTargetPriority = true,
				AllowFireDistribution = true,
				AdvancedFireDistribution = true,
			},
            HardPoint = new HardPointDef
            {
                PartName = "Laser Anti-Missile",
                DeviateShotAngle = 0f,
                AimingTolerance = 2f,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.06f,
                    ElevateRate = 0.06f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -20,
                    MaxElevation = 90,
                    InventorySize = 0f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = new OtherDef
                {
                    ConstructPartCap = 0,
					DisableLosCheck = false,
					NoVoxelLosCheck = true,
                    Debug = false,
                    RestrictionRadius = 0f,
                    CheckInflatedBox = false,
                    CheckForAnyWeapon = false,
                },
                Loading = new LoadingDef 
				{
                    RateOfFire = 1200,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    HeatPerShot = 2,
                    MaxHeat = 200,
                    Cooldown = .95f,
                    HeatSinkRate = 4,
                    DegradeRof = true,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "PDTFiringSound",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "WepTurretGatlingRotate",
                    BarrelRotationSound = "",
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "PDTFlash",
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: -0.25),
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 600,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
			Ammos = new[] 
			{
                Lasers_AMS,
            },
        };		
    }
}
