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
        WeaponDefinition LargeInteriorTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "LargeInteriorTurret",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "InteriorTurretBase2",
                        AzimuthPartId = "InteriorTurretBase1",
                        ElevationPartId = "InteriorTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                },
                Muzzles = new []
                {
                    "muzzle_projectile",
                },
            },
            Targeting = new TargetingDef
            {
                Threats = new[]
                {
                    Characters,
                },
                SubSystems = new[] 
				{
                   Offense, Jumping, Utility, Power, Thrust, Production,
                },
                ClosestFirst = false,
                IgnoreDumbProjectiles = true,
                LockedSmartOnly = false,
                MaxTargetDistance = 700,
                MinTargetDistance = 0,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Interior Turret",
                DeviateShotAngle = 0.3f,
                AimingTolerance = 4f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.03f,
                    ElevateRate = 0.03f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -76,
                    MaxElevation = 90,
                    InventorySize = 0.6f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = new OtherDef
                {
                    ConstructPartCap = 0,
                    RotateBarrelAxis = 0,
                    EnergyPriority = 0,
					DisableLosCheck = false,
					NoVoxelLosCheck = false,
                    Debug = false,
                    RestrictionRadius = 0f,
                    CheckInflatedBox = false,
                    CheckForAnyWeapon = false,
                },
                Loading = new LoadingDef
                {
                    RateOfFire = 600,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 180,
                    ShotsInBurst = 30, // Paces the 200-round box like the 30-round magazine; above the magazine's size, effects run on through the pause (hub GVK-Settings#905)
                    DelayAfterBurst = 180, // No longer than ReloadTime, so a magazine's reload covers it
					MagsToLoad = 1,
					GiveUpAfter = false,
					GoHomeToReload = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "WepTurretInteriorFire",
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
                        Name = "Muzzle_Flash",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Loop = true,
                            Restart = true,
                            MaxDistance = 800,
                            MaxDuration = 0,
                            Scale = 3f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                Ballistics_Interior, // First, so a turret starts on the magazine
                Ballistics_Interior_Box,
            },
        };

        // Magazine only: MES restocks every ammo a turret lists, which would put boxes in lootable NPC turrets.
        // MES finds definitions by PartName, so this one needs its own.
        WeaponDefinition LargeInteriorTurret_NPC
        {
            get
            {
                var weapon = LargeInteriorTurret;
                weapon.Assignments.MountPoints[0].SubtypeId = "LargeInteriorTurret_NPC";
                weapon.HardPoint.PartName = "Interior Turret NPC";
                weapon.HardPoint.Loading.ShotsInBurst = 0;
                weapon.HardPoint.Loading.DelayAfterBurst = 0;
                weapon.Ammos = new[]
                {
                    Ballistics_Interior,
                };
                return weapon;
            }
        }
    }
}
