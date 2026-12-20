using VRageMath;
using System.Collections.Generic;
using static Scripts.Structure;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.ModelAssignmentsDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.Prediction;
using static Scripts.Structure.WeaponDefinition.TargetingDef.BlockTypes;
using static Scripts.Structure.WeaponDefinition.TargetingDef.Threat;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef.HardwareType;

namespace Scripts
{
    partial class Parts
    {
        // The Thor (the Hurricane until hub GVK-Settings#876), a Kharak Arsenal gun (#871): this definition is its source.
        // Kharak Arsenal's tools/Export-FromServerPack.ps1 copies it and keeps only the player mount. It mounts the player
        // block, the NPC block and the hidden legacy ARYXHurricaneCannon that Kharak grids placed before the rename.
        WeaponDefinition ThorTurret => new WeaponDefinition
        {

            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] {
                    new MountPointDef {
                        SubtypeId = "KharakArsenal_ThorTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef {
                        SubtypeId = "KharakArsenal_ThorTurret_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef {
                        SubtypeId = "ARYXHurricaneCannon",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                },
                Muzzles = new[] {
                    "muzzle_projectile_1",
                    "muzzle_projectile_2",
                },
                Ejector = "",
                Scope = "muzzle_projectile_1",
            },
            Targeting = new TargetingDef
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
                IgnoreDumbProjectiles = false,
                LockedSmartOnly = false,
                MinimumDiameter = 0,
                MaximumDiameter = 0,
                MaxTargetDistance = 3000,
                MinTargetDistance = 0,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Thor Turret",
                DeviateShotAngle = 0.03f,
                AimingTolerance = 0.5f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 0,
                AddToleranceToTracking = false,
                CanShootSubmerged = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.003f,
                    ElevateRate = 0.003f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -10,
                    MaxElevation = 45,
                    FixedOffset = false,
                    InventorySize = 8f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 120,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 600,
                    DelayUntilFire = 0,
                    MagsToLoad = 2,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "HeavyCannon_Fire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 150,
                },
                Graphics = new HardPointParticleDef
                {

                    Effect1 = new ParticleDef
                    {
                        Name = "MD_305_Muzzle_Thor",
                        Color = Color(red: 1, green: 1, blue: 1f, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0),

                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = true,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] {
                Ballistics_HeavyCannon,
            },
            Animations = ThorTurretAnims,
        };
        WeaponDefinition odin_def => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] {
                    new MountPointDef {
                        SubtypeId = "odin",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrelsTubes",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "blank"
                    },
                    new MountPointDef {
                        SubtypeId = "odin_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrelsTubes",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "blank"
                    },
                },
                Muzzles = new[] {
                    "muzzle_missile_001",
					"muzzle_missile_002",
                    "muzzle_missile_003",
                    "muzzle_missile_004",
                },
                Ejector = "",
                Scope = "camera",
            },
            Targeting = new TargetingDef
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
                IgnoreDumbProjectiles = false,
                LockedSmartOnly = false,
                MinimumDiameter = 0,
                MaximumDiameter = 0,
                MaxTargetDistance = 4000,
                MinTargetDistance = 0,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Odin Turret",
                DeviateShotAngle = 0.003f,
                AimingTolerance = 0.03f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 0,
                AddToleranceToTracking = false,
                CanShootSubmerged = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.003f,
                    ElevateRate = 0.003f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -20,
                    MaxElevation = 70,
                    FixedOffset = false,
                    InventorySize = 16f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 120,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 1200,
                    DelayUntilFire = 0,
                    MagsToLoad = 4,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "HeavyCannon_Fire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 150,
                },
                Graphics = new HardPointParticleDef
                {

                    Effect1 = new ParticleDef
                    {
                        Name = "MD_305_Muzzle",
                        Color = Color(red: 1, green: 1, blue: 1f, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0),

                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = true,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] {
                Ballistics_HeavyCannon_Odin,
            },
            //Animations =,
            //Upgrades = UpgradeModules,
        };
    }
}