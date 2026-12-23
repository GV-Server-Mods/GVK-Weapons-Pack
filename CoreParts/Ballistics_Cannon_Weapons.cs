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
		private TargetingDef Ballistics_Cannons_Targeting_LargeTurret => new TargetingDef 
		{
			Threats = new[] 
			{
				Grids,
			},
			SubSystems = new[] 
			{
				Offense, Jumping, Utility, Power, Thrust, Production,
			},
			ClosestFirst = false,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MaxTargetDistance = 2200,
			MinTargetDistance = 20,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 1000,
		};

		private TargetingDef Ballistics_Cannons_Targeting_SmallTurret => new TargetingDef 
		{
			Threats = new[] 
			{
				Grids,
			},
			SubSystems = new[] 
			{
				Offense, Jumping, Utility, Power, Thrust, Production,
			},
			ClosestFirst = false,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MaxTargetDistance = 2000,
			MinTargetDistance = 10,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 1000,
		};

		private void ConfigureCycloneMuzzleFx(WeaponDefinition weapon)
		{
			weapon.HardPoint.Graphics.Effect1.DisableCameraCulling = false;
			weapon.HardPoint.Graphics.Effect1.Extras.MaxDistance = 2000;
			weapon.HardPoint.Graphics.Effect1.Extras.MaxDuration = 0;
		}

		WeaponDefinition AryxCycloneTurret
		{
			get
			{
				var weapon = LargeBlockArtilleryTurret;
				weapon.Assignments.MountPoints[0].SubtypeId = "ARYXCycloneCannon";
				weapon.Assignments.MountPoints[1].SubtypeId = "ARYXCycloneCannon_NPC";
				weapon.Assignments.Muzzles = new[] { "muzzle_projectile_1" };
				weapon.Assignments.Scope = "muzzle_projectile_1";
				weapon.HardPoint.PartName = "Tsunami Turret";
				weapon.HardPoint.Loading.ReloadTime = 68; // 1 shell / 68 ticks = 0.882 shots/s, ~Cyclone & 155 (0.889) without a double-tap that breaks the recoil animation
				weapon.HardPoint.Loading.MagsToLoad = 1;
				ConfigureCycloneMuzzleFx(weapon);
				weapon.Animations = AryxCycloneAnims;
				return weapon;
			}
		}

		WeaponDefinition GVK_CycloneCannonTurret
		{
			get
			{
				var weapon = LargeBlockArtilleryTurret;
				weapon.Assignments.MountPoints[0].SubtypeId = "GVK_CycloneCannonTurret";
				weapon.Assignments.MountPoints[1].SubtypeId = "GVK_CycloneCannonTurret_NPC";
				weapon.Assignments.Muzzles = new[] { "muzzle_missile_1", "muzzle_missile_2" };
				weapon.Assignments.Scope = "scope";
				weapon.HardPoint.PartName = "Cyclone Turret";
				ConfigureCycloneMuzzleFx(weapon);
				return weapon;
			}
		}

		// Warfare 3 Type II reskin: its own clone, so the Cyclone clones above don't inherit its mounts
		WeaponDefinition LargeBlockArtilleryTurretType2
		{
			get
			{
				var weapon = LargeBlockArtilleryTurret;
				weapon.Assignments.MountPoints[0].SubtypeId = "LargeCalibreTurretType2";
				weapon.Assignments.MountPoints[1].SubtypeId = "LargeCalibreTurretType2_NPC";
				return weapon;
			}
		}

        WeaponDefinition LargeBlockArtilleryTurret => new WeaponDefinition
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "LargeCalibreTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "LargeCalibreTurret_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                 },
                Muzzles = new[] 
				{
                    "muzzle_missile_001",
                    "muzzle_missile_002",
                },
                Ejector = "",
                Scope = "camera",
            },
            Targeting = Ballistics_Cannons_Targeting_LargeTurret,
            HardPoint = new HardPointDef 
			{
                PartName = "155mm Turret",
                DeviateShotAngle = 0.2f,
                AimingTolerance = 0.8f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef 
				{
                    RotateRate = 0.004f,
                    ElevateRate = 0.004f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -15,
                    MaxElevation = 75,
                    InventorySize = 1.2f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef 
				{
                    RateOfFire = 240, // 180
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 120,
                    GiveUpAfter = false,
					MagsToLoad = 2,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "MD_VanillaCannonShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "WepShipGatlingNoAmmo",
                    HardPointRotationSound = "WepTurretGatlingRotate",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = true,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_Muzzle_Flash_MediumCalibre",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                LargeCalibreAmmo,
                LargeCalibreAmmoHE,
            },
        };

        WeaponDefinition LargeBlockArtillery => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "LargeBlockLargeCalibreGun",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef
					{
                        SubtypeId = "LargeBlockLargeCalibreGunType2",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    /*new MountPointDef
					{
                        SubtypeId = "LargeBlockLargeCalibreGun_NPC", // Block Subtypeid. Your Cubeblocks contain this information
                        SpinPartId = "None", // For weapons with a spinning barrel such as Gatling Guns. Subpart_Boomsticks must be written as Boomsticks.
                        MuzzlePartId = "None", // The subpart where your muzzle empties are located. This is often the elevation subpart. Subpart_Boomsticks must be written as Boomsticks.
                        AzimuthPartId = "None", // Your Rotating Subpart, the bit that moves sideways.
                        ElevationPartId = "None",// Your Elevating Subpart, that bit that moves up.
                        DurabilityMod = 0.5f, // GeneralDamageMultiplier, 0.25f = 25% damage taken.
                        IconName = "" // Overlay for block inventory slots, like reactors, refineries, etc.
                    },*/
                 },
                Muzzles = new[] 
				{
                    "muzzle_missile_001",
                },
                Ejector = "",
                Scope = "muzzle_missile_001",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef 
            {
                PartName = "155mm Cannon",
                DeviateShotAngle = 0.1f,
                AimingTolerance = 30f,
                AimLeadingPrediction = Accurate,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef 
				{
                    InventorySize = 0.6f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
					IdlePower = 0.001f,
                },
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef 
				{
                    RateOfFire = 40, // 180
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 90,
                    GiveUpAfter = false,
					MagsToLoad = 4,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "MD_VanillaCannonShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "WepShipGatlingNoAmmo",
                    HardPointRotationSound = "WepTurretGatlingRotate",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = true,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_Muzzle_Flash_MediumCalibre",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                LargeCalibreAmmo,
                LargeCalibreAmmoHE,
            },
        };

		WeaponDefinition VehicleTurret122mm
		{
			get
			{
				var weapon = LargeBlockArtilleryTurret;
				weapon.Assignments.MountPoints = new[]
				{
					new MountPointDef
					{
						SubtypeId = "OKI122mmVT",
						SpinPartId = "Boomsticks",
						MuzzlePartId = "MissileTurretBarrels",
						AzimuthPartId = "MissileTurretBase1",
						ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = 0.5f,
						IconName = "",
					},
					new MountPointDef
					{
						SubtypeId = "OKI122mmVT_NPC",
						SpinPartId = "Boomsticks",
						MuzzlePartId = "MissileTurretBarrels",
						AzimuthPartId = "MissileTurretBase1",
						ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = 0.5f,
						IconName = "",
					},
				};
				weapon.Assignments.Muzzles = new[] { "muzzle_projectile_1" };
				weapon.Assignments.Scope = "";
				weapon.Targeting = Ballistics_Cannons_Targeting_SmallTurret;
				weapon.HardPoint.PartName = "155mm Cannon Turret";
				weapon.HardPoint.AimingTolerance = 0.5f;
				weapon.HardPoint.Ai = Common_Weapons_Hardpoint_Ai_BasicTurret;
				weapon.HardPoint.HardWare.RotateRate = 0.010f;
				weapon.HardPoint.HardWare.ElevateRate = 0.010f;
				weapon.HardPoint.HardWare.InventorySize = 1.8f;
				weapon.HardPoint.Loading.RateOfFire = 40;
				weapon.HardPoint.Loading.ReloadTime = 90;
				weapon.HardPoint.Loading.MagsToLoad = 1;
				return weapon;
			}
		}

		WeaponDefinition SmallCannon122mm
		{
			get
			{
				var weapon = LargeBlockArtillery;
				weapon.Assignments.MountPoints = new[]
				{
					new MountPointDef
					{
						SubtypeId = "OKI122mmSGfixed",
						SpinPartId = "Boomsticks",
						MuzzlePartId = "None",
						AzimuthPartId = "None",
						ElevationPartId = "None",
						DurabilityMod = 0.5f,
						IconName = "",
					},
				};
				weapon.Assignments.Muzzles = new[] { "muzzle_projectile_1" };
				weapon.Assignments.Scope = "";
				weapon.HardPoint.HardWare.InventorySize = 0.3f;
				weapon.HardPoint.Loading.MagsToLoad = 1;
				return weapon;
			}
		}
		//NPC Weapons with auto-aim
		WeaponDefinition LargeBlockArtillery_NPC
        {
            get
            {
                var weapon = LargeBlockArtillery;
                weapon.Assignments.MountPoints[0].SubtypeId = "LargeBlockLargeCalibreGun_NPC";
                weapon.Assignments.MountPoints[1].SubtypeId = "LargeBlockLargeCalibreGunType2_NPC";
                weapon.Ammos = new[]
                {
                    Ballistics_Cannon_NPC,
                    Ballistics_Cannon_NPC_Fragment1,
                };
                return weapon;
            }
        }
		WeaponDefinition SmallCannon122mm_NPC
        {
            get
            {
                var weapon = SmallCannon122mm;
                weapon.Assignments.MountPoints[0].SubtypeId = "OKI122mmSGfixed_NPC";
                weapon.Ammos = new[]
                {
                    Ballistics_Cannon_NPC,
                    Ballistics_Cannon_NPC_Fragment1,
                };
                return weapon;
            }
        }
    }
}
