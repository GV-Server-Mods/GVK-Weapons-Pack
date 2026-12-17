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


		private TargetingDef Ballistics_Gatlings_Targeting => new TargetingDef 
		{
			Threats = new[] 
			{
				Projectiles, Characters, Grids,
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
			MaxTargetDistance = 1500,
			MinTargetDistance = 0,
			TopTargets = 4,
			CycleTargets = 0,
			TopBlocks = 8,
			CycleBlocks = 0,
			StopTrackingSpeed = 1000,
			AllowSwitchTargetPriority = true,
			AllowFireDistribution = true,
			AdvancedFireDistribution = true,
		};
		private TargetingDef Ballistics_Gatlings_Targeting_Long => new TargetingDef 
		{
			Threats = new[] 
			{
				Projectiles, Characters, Grids,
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
			MaxTargetDistance = 1600,
			MinTargetDistance = 0,
			TopTargets = 4,
			CycleTargets = 0,
			TopBlocks = 8,
			CycleBlocks = 0,
			StopTrackingSpeed = 1000,
			AllowSwitchTargetPriority = true,
			AllowFireDistribution = true,
			AdvancedFireDistribution = true,
		};
		private HardwareDef Ballistics_Gatlings_Hardpoint_HardWare = new HardwareDef 
		{
			RotateRate = 0.03f,
			ElevateRate = 0.03f,
			MinAzimuth = -180,
			MaxAzimuth = 180,
			MinElevation = -20,
			MaxElevation = 90,
			HomeAzimuth = 0,
			HomeElevation = 0,
			InventorySize = 0.6f,
			Type = BlockWeapon,
			IdlePower = 0.01f,
		};
		private OtherDef Ballistics_Gatlings_Hardpoint_Other = new OtherDef 
		{
			ConstructPartCap = 0,
			RotateBarrelAxis = 3,
			DisableLosCheck = false,
			NoVoxelLosCheck = false,
 			Debug = false,
			RestrictionRadius = 0,
			CheckInflatedBox = false,
			CheckForAnyWeapon = false,
		};
		private LoadingDef Ballistics_Gatlings_Hardpoint_Loading = new LoadingDef 
		{
			RateOfFire = 1500,
			BarrelSpinRate = 0,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			SkipBarrels = 0,
			ReloadTime = 192,
			DelayUntilFire = 0,
			HeatPerShot = 0,
			MaxHeat = 0,
			Cooldown = 0f,
			HeatSinkRate = 0,
			DegradeRof = false,
			ShotsInBurst = 0,
			DelayAfterBurst = 0,
			FireFull = false,
			GiveUpAfter = false,
			DeterministicSpin = false,
			MagsToLoad = 4,
			SpinFree = true,
			StayCharged = false,
			MaxActiveProjectiles = 0,
			MaxReloads = 0,
			GoHomeToReload = false,
			DropTargetUntilLoaded = false,
		};
		// Sentinel only (hub GVK-Settings#864): 120 shots, a 3.2 s pause and a near-instant reload, so a 30-round
		// Kharak box and a 140-round vanilla box fire the same rhythm.
		private LoadingDef Ballistics_Gatlings_Sentinel_Loading = new LoadingDef
		{
			RateOfFire = 1500,
			BarrelSpinRate = 0,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			SkipBarrels = 0,
			ReloadTime = 4,
			DelayUntilFire = 0,
			HeatPerShot = 0,
			MaxHeat = 0,
			Cooldown = 0f,
			HeatSinkRate = 0,
			DegradeRof = false,
			ShotsInBurst = 120,
			DelayAfterBurst = 192,
			FireFull = false,
			GiveUpAfter = false,
			DeterministicSpin = false,
			MagsToLoad = 4,
			SpinFree = true,
			StayCharged = false,
			MaxActiveProjectiles = 0,
			MaxReloads = 0,
			GoHomeToReload = false,
			DropTargetUntilLoaded = false,
		};
		// Sentinel only (hub GVK-Settings#864): FireSoundNoBurst = false stops the firing loop in the 3.2 s burst pause.
		// WeaponCore reads it only when a box holds a full burst (vanilla 140); Kharak's 30-round box makes the pause a reload,
		// which stops the loop anyway.
		private HardPointAudioDef Ballistics_Gatlings_Sentinel_Audio = new HardPointAudioDef
		{
			PreFiringSound = "",
			FiringSound = "MD_GatlingLoopFire", // MD_GatlingBlisterFire, WepTurretInteriorFire, ArcWepShipGatlingShot, MD_GatlingLoop
			FiringSoundPerShot = false,
			ReloadSound = "",
			NoAmmoSound = "WepShipGatlingNoAmmo",
			HardPointRotationSound = "WepTurretGatlingRotate",
			BarrelRotationSound = "MD_GatlingBarrelLoop",
			FireSoundEndDelay = 0,
			FireSoundNoBurst = false,
		};
		private HardPointAudioDef Ballistics_Gatlings_Hardpoint_Audio = new HardPointAudioDef
		{
			PreFiringSound = "", 
			FiringSound = "MD_GatlingLoopFire", // MD_GatlingBlisterFire, WepTurretInteriorFire, ArcWepShipGatlingShot, MD_GatlingLoop
			FiringSoundPerShot = false,
			ReloadSound = "",
			NoAmmoSound = "WepShipGatlingNoAmmo", 
			HardPointRotationSound = "WepTurretGatlingRotate", 
			BarrelRotationSound = "MD_GatlingBarrelLoop",
			FireSoundEndDelay = 0,
			FireSoundNoBurst = true,
		};
		private HardPointParticleDef Ballistics_Gatlings_Hardpoint_Graphics = new HardPointParticleDef 
		{
			Effect1 = new ParticleDef
			{
				Name = "MD_Muzzle_Flash_Vulcan",
				Offset = new Vector3D(0f,0f,-1.75f),
				Extras = new ParticleOptionDef
				{
					Loop = true,
					Restart = false,
					MaxDistance = 1000,
					MaxDuration = 0,
					Scale = 1f,
				},
			},
		};
		private HardPointParticleDef Ballistics_Gatlings_Hardpoint_Graphics_Small = new HardPointParticleDef 
		{
			Effect1 = new ParticleDef
			{
				Name = "MD_Muzzle_Flash_Vulcan",
				Offset = new Vector3D(0f,0f,0f),
				Extras = new ParticleOptionDef
				{
					Loop = true,
					Restart = false,
					MaxDistance = 1000,
					MaxDuration = 0,
					Scale = 1f,
				},
			},
		};
		private HardPointParticleDef Ballistics_Gatlings_Hardpoint_Graphics_Vulcan = new HardPointParticleDef 
		{
			Effect1 = new ParticleDef
			{
				Name = "MD_Muzzle_Flash_Vulcan",
				Offset = new Vector3D(0f,0f,0f),
				Extras = new ParticleOptionDef
				{
					Loop = true,
					Restart = false,
					MaxDistance = 1000,
					MaxDuration = 0,
					Scale = 1f,
				},
			},
		};


		// The Sentinel, a Kharak Arsenal gun (hub GVK-Settings#871): this is its source. Kharak Arsenal's
		// tools/Export-FromServerPack.ps1 copies it, with the helpers and ammo it uses, and keeps only the player mount.
		// One weapon setup on the player block, the NPC block and the hidden legacy SentinelTurret that Kharak grids placed
		// before the rename (hub GVK-Settings#869). LargeGatlingTurret below starts from it.
		WeaponDefinition SentinelTurret => new WeaponDefinition
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_SentinelTurret",
                        SpinPartId = "SentinelBarrel",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "None",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_SentinelTurret_NPC",
                        SpinPartId = "SentinelBarrel",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "None",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SentinelTurret",
                        SpinPartId = "SentinelBarrel",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "None",
                    },
                },
                Muzzles = new []
                {
					"Sentinelmuzzle_1",
                },
				Ejector = "ejector",
				Scope = "Sentinelmuzzle_1",
            },
            Targeting = Ballistics_Gatlings_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "Sentinel Turret",
                DeviateShotAngle = 0.15f,
                AimingTolerance = 30f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 10,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = Ballistics_Gatlings_Hardpoint_HardWare,
				Other = Ballistics_Gatlings_Hardpoint_Other,
                Loading = Ballistics_Gatlings_Sentinel_Loading,
				Audio = Ballistics_Gatlings_Sentinel_Audio,
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_Muzzle_Flash_Vulcan",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = true,
                            Restart = false,
                            MaxDistance = 1000,
                            MaxDuration = 0,
                            Scale = 1f,
						},
                    },
                },
			},
            Ammos = new [] {
                NATO_25x184mm,
            },
        };

		WeaponDefinition LargeGatlingTurret
        {
            get
            {
                var weapon = SentinelTurret;
                weapon.Assignments = new ModelAssignmentsDef
				{
					MountPoints = new[]
					{
						new MountPointDef 
						{
							SubtypeId = "LargeGatlingTurret",
							SpinPartId = "Boomsticks",
							MuzzlePartId = "GatlingBarrel",
							AzimuthPartId = "GatlingTurretBase1",
							ElevationPartId = "GatlingTurretBase2",
							DurabilityMod = 0.5f,
							IconName = "",
						},
						new MountPointDef 
						{
							SubtypeId = "LargeGatlingTurret_NPC",
							SpinPartId = "Boomsticks",
							MuzzlePartId = "GatlingBarrel",
							AzimuthPartId = "GatlingTurretBase1",
							ElevationPartId = "GatlingTurretBase2",
							DurabilityMod = 0.5f,
							IconName = "",
						},
						new MountPointDef 
						{
							SubtypeId = "LargeGatlingTurretReskin",
							SpinPartId = "Boomsticks",
							MuzzlePartId = "GatlingTurretReskinBarrel",
							AzimuthPartId = "GatlingTurretBase1",
							ElevationPartId = "GatlingTurretBase2",
							DurabilityMod = 0.5f,
							IconName = "",
						},
						new MountPointDef 
						{
							SubtypeId = "LargeGatlingTurretReskin_NPC",
							SpinPartId = "Boomsticks",
							MuzzlePartId = "GatlingTurretReskinBarrel",
							AzimuthPartId = "GatlingTurretBase1",
							ElevationPartId = "GatlingTurretBase2",
							DurabilityMod = 0.5f,
							IconName = "",
						},
					},
					Muzzles = new []
					{
						"muzzle_projectile_1",
					},
				};
				weapon.HardPoint.PartName = "CIWS Large";
				weapon.HardPoint.Graphics = Ballistics_Gatlings_Hardpoint_Graphics;
				weapon.HardPoint.Loading = Ballistics_Gatlings_Hardpoint_Loading; // keeps the shared reload, not the Sentinel's bursts
				weapon.HardPoint.Audio = Ballistics_Gatlings_Hardpoint_Audio; // keeps the shared sound, not the Sentinel's silent burst pause
                return weapon;
            }
        }

        WeaponDefinition SmallGatlingTurret => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingTurret",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "GatlingBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingTurret_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "GatlingBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingTurretReskin",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "GatlingTurretBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingTurretReskin_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "GatlingTurretBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                },
                Muzzles = new []
                {
                    "muzzle_projectile",
                },
            },
            Targeting = Ballistics_Gatlings_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "CWIS",
                DeviateShotAngle = 0.15f,
                AimingTolerance = 30f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 10,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.03f,
                    ElevateRate = 0.03f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -10,
                    MaxElevation = 90,
                    InventorySize = 0.3f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Ballistics_Gatlings_Hardpoint_Other,
                Loading = Ballistics_Gatlings_Hardpoint_Loading,
				Audio = Ballistics_Gatlings_Hardpoint_Audio,
                Graphics = Ballistics_Gatlings_Hardpoint_Graphics_Small,
            },
			Ammos = new[] {
                NATO_25x184mm,
            },
        };

        WeaponDefinition SmallGatlingGun => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingGun",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "Barrel",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingGunWarfare2",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "Barrel",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingGun_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "Barrel",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingGunWarfare2_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "Barrel",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                },
                Muzzles = new []
                {
                    "muzzle_projectile",
                },
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Gatling Gun",
                DeviateShotAngle = 0.15f,
                AimingTolerance = 60f,
                AimLeadingPrediction = Advanced,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 0.3f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.001f,
                },
                Other = Ballistics_Gatlings_Hardpoint_Other,
                Loading = Ballistics_Gatlings_Hardpoint_Loading,
				Audio = Ballistics_Gatlings_Hardpoint_Audio,
                Graphics = Ballistics_Gatlings_Hardpoint_Graphics_Small,
            },
			Ammos = new[] {
                NATO_25x184mm,
            },
        };

        WeaponDefinition SmallGatlingGun_Gimbal => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingGun_Gimbal",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "GatlingBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallGatlingGun_Gimbal_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "GatlingBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingTurretBase2",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                },
                Muzzles = new []
                {
                    "muzzle_projectile",
                },
            },
            Targeting = Ballistics_Gatlings_Targeting_Long,
            HardPoint = new HardPointDef
            {
                PartName = "Gatling Gimbal",
                DeviateShotAngle = 0.15f,
                AimingTolerance = 7f,
                AimLeadingPrediction = Advanced,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.01f,
                    ElevateRate = 0.01f,
                    MinAzimuth = -15,
                    MaxAzimuth = 15,
                    MinElevation = -15,
                    MaxElevation = 15,
                    InventorySize = 0.3f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.005f,
				},
                Other = Ballistics_Gatlings_Hardpoint_Other,
                Loading = Ballistics_Gatlings_Hardpoint_Loading,
				Audio = Ballistics_Gatlings_Hardpoint_Audio,
                Graphics = Ballistics_Gatlings_Hardpoint_Graphics_Small,
            },

			Ammos = new[] 
			{
                NATO_25x184mm,
            },
        };
		
        private TargetingDef Ballistics_Gatlings_Targeting_Avenger = new TargetingDef
        {
            Threats = new[]
            {
                Projectiles, Characters, Grids,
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
            MaxTargetDistance = 1600,
            MinTargetDistance = 0,
            TopTargets = 4,
            CycleTargets = 0,
            TopBlocks = 8,
            CycleBlocks = 0,
            StopTrackingSpeed = 1000,
            AllowSwitchTargetPriority = true,
            AllowFireDistribution = true,
            AdvancedFireDistribution = true,
        };

        private AiDef Ballistics_Gatlings_Hardpoint_Ai_AvengerAim = new AiDef
        {
            TrackTargets = true,
            TurretAttached = true,
            TurretController = true,
            PrimaryTracking = true,
            LockOnFocus = false,
            SuppressFire = true,
            OverrideLeads = false,
            DefaultLeadGroup = 1,
            TargetGridCenter = false,
            PainterUseMaxTargeting = true,
            UseLimitlessPDSolver = false,
        };

        private AiDef Ballistics_Gatlings_Hardpoint_Ai_SecondaryTurret = new AiDef
        {
            TrackTargets = false,
            TurretAttached = true,
            TurretController = true,
            PrimaryTracking = false,
            LockOnFocus = false,
            SuppressFire = false,
            OverrideLeads = false,
            DefaultLeadGroup = 1,
            TargetGridCenter = false,
            PainterUseMaxTargeting = true,
            UseLimitlessPDSolver = false,
        };

        // The pod drive tracks nothing itself: it pitches the pods after the sight's target, like _L/_R.
        private AiDef Ballistics_Gatlings_Hardpoint_Ai_AvengerPodDrive = new AiDef
        {
            TrackTargets = false,
            TurretAttached = true,
            TurretController = true,
            PrimaryTracking = false,
            LockOnFocus = false,
            SuppressFire = true,
            OverrideLeads = false,
            DefaultLeadGroup = 1,
            TargetGridCenter = false,
            PainterUseMaxTargeting = true,
            UseLimitlessPDSolver = false,
        };

        // The sight already checks line of sight for the shared target; the pod drive's own check, from the pods'
        // front, could hit the turret's body mid-swing and drop the target for every Avenger weapon.
        private OtherDef Ballistics_Gatlings_Hardpoint_Other_AvengerPodDrive = new OtherDef
        {
            ConstructPartCap = 0,
            RotateBarrelAxis = 0,
            AllowScopeOutsideObb = false,
            DisableLosCheck = true,
            NoVoxelLosCheck = false,
            Debug = false,
            RestrictionRadius = 0,
            CheckInflatedBox = false,
            CheckForAnyWeapon = false,
            ProhibitLGTargeting = false,
            ProhibitSGTargeting = false,
            ProhibitSubsystemChanges = false,
        };

        // The Avenger, a Kharak Arsenal gun (hub GVK-Settings#868, #871): these four definitions are its source. Kharak
        // Arsenal's tools/Export-FromServerPack.ps1 copies them and keeps only the player mount. Each mounts the player
        // block, the NPC block and the hidden legacy GVK_AvengerGatlingTurret and _NPC that Kharak grids placed before the
        // rename, so all four ids fight the same.
        // The sight (radome drum) is the non-firing aim weapon the guns are slaved to (owner, 2026-11-29).
        WeaponDefinition GVK_AvengerGatlingTurret_Aim => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerSight",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerSight",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerSight",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerSight",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerSight",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerSight",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerSight",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerSight",
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new[] {
                    "muzzle_sight",
                },
                Ejector = "",
                Scope = "scope_sight",
            },
            Targeting = Ballistics_Gatlings_Targeting_Avenger,
            HardPoint = new HardPointDef
            {
                PartName = "Avenger Aim",
                DeviateShotAngle = 0f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 0,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Ballistics_Gatlings_Hardpoint_Ai_AvengerAim,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.03f,
                    ElevateRate = 0.03f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -15,
                    MaxElevation = 80,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 0.45f,
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 1,
                    BarrelSpinRate = 0,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
                    FireFull = false,
                    ReloadTime = 1,
                    MagsToLoad = 1,
                    DelayUntilFire = 0,
                    SpinFree = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "",
                    FiringSoundPerShot = false,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "WepTurretGatlingRotate",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = false,
                },
                Graphics = new HardPointParticleDef(),
            },
            Ammos = new[]
            {
                NATO_25x184mm_CenterAim,
            },
        };

        // Hidden: pitches both pods (AvengerElevCenter). One weapon tilts one part, and the sight and the pods
        // tilt separately. MinAzimuth = MaxAzimuth = 0 makes it elevation-only, so it never writes AvengerAzimuth,
        // and it measures its tilt against the azimuth body [HARD, WC WeaponController.cs AimBarrel/UpdatePivotPos].
        WeaponDefinition GVK_AvengerGatlingTurret_PodDrive => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerElevCenter",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerElevCenter",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerElevCenter",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerElevCenter",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerElevCenter",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerElevCenter",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerElevCenter",
                        AzimuthPartId = "AvengerAzimuth",
                        ElevationPartId = "AvengerElevCenter",
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new[] {
                    "muzzle_center",
                },
                Ejector = "",
                Scope = "scope_center",
            },
            Targeting = Ballistics_Gatlings_Targeting_Avenger,
            HardPoint = new HardPointDef
            {
                PartName = "Avenger Pod Drive",
                DeviateShotAngle = 0f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 0,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Ballistics_Gatlings_Hardpoint_Ai_AvengerPodDrive,
                HardWare = new HardwareDef
                {
                    // 0: elevation-only gets a +/-AimingTolerance azimuth window; stepping its unused azimuth hit that
                    // window two ticks into any swing and dropped the shared target (MathFuncs.WeaponLookAt, AimAi).
                    RotateRate = 0f,
                    ElevateRate = 0.03f,
                    MinAzimuth = 0,
                    MaxAzimuth = 0,
                    MinElevation = -15,
                    MaxElevation = 80,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    // Pitch the pods from the firing barrels' height, not WC's default (the pod model's box centre,
                    // 7.65 cm higher), so rounds don't land 7.65 cm low (owner, 2026-12-02).
                    Offset = Vector(x: 0, y: -0.0765, z: 0),
                    InventorySize = 0.45f,
                    Type = BlockWeapon,
                },
                Other = Ballistics_Gatlings_Hardpoint_Other_AvengerPodDrive,
                Loading = new LoadingDef
                {
                    RateOfFire = 1,
                    BarrelSpinRate = 0,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
                    FireFull = false,
                    ReloadTime = 1,
                    MagsToLoad = 1,
                    DelayUntilFire = 0,
                    SpinFree = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "",
                    FiringSoundPerShot = false,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = false,
                },
                Graphics = new HardPointParticleDef(),
            },
            Ammos = new[]
            {
                NATO_25x184mm_CenterAim,
            },
        };

        WeaponDefinition GVK_AvengerGatlingTurret_L => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletL",
                        AzimuthPartId = "AvengerMantletL",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletL", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletL",
                        AzimuthPartId = "AvengerMantletL",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletL", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletL",
                        AzimuthPartId = "AvengerMantletL",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletL", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletL",
                        AzimuthPartId = "AvengerMantletL",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletL", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new[] {
                    "muzzle_missile_1",
                },
                Ejector = "",
                Scope = "scope_L",
            },
            Targeting = Ballistics_Gatlings_Targeting_Avenger,
            HardPoint = new HardPointDef
            {
                PartName = "Avenger Left",
                DeviateShotAngle = 0.10f,
                AimingTolerance = 10f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 10,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Ballistics_Gatlings_Hardpoint_Ai_SecondaryTurret,
                HardWare = new HardwareDef
                {
                    // Toe-in only, in the pitched pod's frame. A side gun at its azimuth limit drops the target
                    // it shares with the sight (SessionUpdate AimAi), so the toe rate is slow enough that a
                    // 180 deg slew swings it at most 16.3 deg. 20 deg (owner, 2026-12-02, for now); past 15 deg
                    // the barrels pass through the radome at high pitch.
                    RotateRate = 0.003f,
                    ElevateRate = 0f,
                    MinAzimuth = -20,
                    MaxAzimuth = 20,
                    MinElevation = 0,
                    MaxElevation = 0,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 0.45f,
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 1000,
                    BarrelSpinRate = 0,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
                    FireFull = false,
                    ReloadTime = 4,
                    MagsToLoad = 7,
                    DelayUntilFire = 0,
                    SpinFree = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "MD_LargeGatlingLoopFire",
                    FiringSoundPerShot = false,
                    ReloadSound = "",
                    NoAmmoSound = "WepShipGatlingNoAmmo",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "MD_GatlingBarrelLoop",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = false,
                },
                Graphics = Ballistics_Gatlings_Hardpoint_Graphics_Vulcan,
            },
            Ammos = new[]
            {
                NATO_25x184mm,
            },
            Animations = GVK_AvengerTurret_Anim_L,
        };

        WeaponDefinition GVK_AvengerGatlingTurret_R => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletR",
                        AzimuthPartId = "AvengerMantletR",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletR", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_AvengerTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletR",
                        AzimuthPartId = "AvengerMantletR",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletR", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletR",
                        AzimuthPartId = "AvengerMantletR",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletR", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
                    {
                        SubtypeId = "GVK_AvengerGatlingTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "AvengerMantletR",
                        AzimuthPartId = "AvengerMantletR",   // the pod rides on AvengerElevCenter; only the mantlet toes in
                        ElevationPartId = "AvengerMantletR", // same part: azimuth-only (WeaponController.UpdatePivotPos)
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new[] {
                    "muzzle_missile_2",
                },
                Ejector = "",
                Scope = "scope_R",
            },
            Targeting = Ballistics_Gatlings_Targeting_Avenger,
            HardPoint = new HardPointDef
            {
                PartName = "Avenger Right",
                DeviateShotAngle = 0.10f,
                AimingTolerance = 10f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 10,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Ballistics_Gatlings_Hardpoint_Ai_SecondaryTurret,
                HardWare = new HardwareDef
                {
                    // Toe-in only, in the pitched pod's frame. A side gun at its azimuth limit drops the target
                    // it shares with the sight (SessionUpdate AimAi), so the toe rate is slow enough that a
                    // 180 deg slew swings it at most 16.3 deg. 20 deg (owner, 2026-12-02, for now); past 15 deg
                    // the barrels pass through the radome at high pitch.
                    RotateRate = 0.003f,
                    ElevateRate = 0f,
                    MinAzimuth = -20,
                    MaxAzimuth = 20,
                    MinElevation = 0,
                    MaxElevation = 0,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 0.45f,
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 1000,
                    BarrelSpinRate = 0,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
                    FireFull = false,
                    ReloadTime = 4,
                    MagsToLoad = 7,
                    DelayUntilFire = 0,
                    SpinFree = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "MD_LargeGatlingLoopFire",
                    FiringSoundPerShot = false,
                    ReloadSound = "",
                    NoAmmoSound = "WepShipGatlingNoAmmo",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "MD_GatlingBarrelLoop",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = false,
                },
                Graphics = Ballistics_Gatlings_Hardpoint_Graphics_Vulcan,
            },
            Ammos = new[]
            {
                NATO_25x184mm,
            },
            Animations = GVK_AvengerTurret_Anim_R,
        };
    }
}
