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
        WeaponDefinition AryxSmallFighterHangar => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "ARYX_Small_Sidekick_Hangar",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.2f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "ARYX_Small_Sidekick_Hangar_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.2f,
                        IconName = ""
                    },
                },
                Muzzles = new[] 
				{
                    "muzzle_projectile_1",
                    "muzzle_projectile_2",
                    "muzzle_projectile_3",
                },
                Ejector = "",
                Scope = "scope",
            },
            Targeting = new TargetingDef
            {
                Threats = new[] 
				{
                    Grids,
                },
				SubSystems = new[] 
				{
                   Offense, Jumping, Utility, Power, Thrust, Production, Any,
				},
				ClosestFirst = true,
				IgnoreDumbProjectiles = true,
				LockedSmartOnly = false,
				MaxTargetDistance = 3000,
				TopTargets = 0,
				TopBlocks = 0,
				StopTrackingSpeed = 1000,
			},
            HardPoint = new HardPointDef
            {
                PartName = "Drone Hangar",
                DeviateShotAngle = 0f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 30,
                AddToleranceToTracking = false,
                CanShootSubmerged = false,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = new AiDef
                {
                    TrackTargets = true,
                    TurretAttached = false,
                    TurretController = false,
                    PrimaryTracking = false,
                    LockOnFocus = false,
                    SuppressFire = false,
                    OverrideLeads = true,
                    DefaultLeadGroup = 0,
                    TargetGridCenter = true,
                },                
                HardWare = new HardwareDef
                {
                    InventorySize = 7.53f,
                    IdlePower = 0.01f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = new OtherDef
                {
					DisableLosCheck = true,
					NoVoxelLosCheck = true,
					AllowNoTargetFiring = true,
                },
                Loading = new LoadingDef
                {
                    RateOfFire = 60, // a shot may take no longer than DelayUntilFire, or the slid-out drone vanishes before the flying one is there
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 600,
                    MagsToLoad = 3,
                    DelayUntilFire = 72, // the slide out, BurrowLaunchTicks
                    ShotsInBurst = 1,
                    FireFull = true,
                    GiveUpAfter = false,
                    MaxActiveProjectiles = 3,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "DOK_MarmotDroneFire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 120,
                },
            },
            Ammos = new[] 
			{
				Others_Drone_Offense_Advanced,
				Others_Drone_Defense_Main,
				AutocannonClip_Drone,
            },
            Animations = AryxSmallHangarAnimations,
        };
    }
}
