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

namespace Scripts {   
    partial class Parts {

		private UiDef Other_Flare_Hardpoint_Ui = new UiDef 
		{
			RateOfFire = true,
			RateOfFireMin = 0.25f,
			DamageModifier = false,
			ToggleGuidance = false,
			EnableOverload = false,
			AlternateUi = false,
			DisableStatus = false,
			DisableSupportingPD = true,
			ProhibitShotDelay = true,
			ProhibitBurstCount = true,
		};

        WeaponDefinition LargeFlareWC => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] {
                    new MountPointDef {
                        SubtypeId = "LargeFlareLauncher",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                 },
                Muzzles = new[] {
                    "muzzle_missile_033",
					"muzzle_missile_034",
					"muzzle_missile_035",
					"muzzle_missile_036",
					"muzzle_missile_037",
					"muzzle_missile_038",
					"muzzle_missile_039",
					"muzzle_missile_040",
					"muzzle_missile_041",
					"muzzle_missile_042",
					"muzzle_missile_043",
					"muzzle_missile_044",
					"muzzle_missile_045",
					"muzzle_missile_046",
					"muzzle_missile_047",
					"muzzle_missile_048",
					"muzzle_missile_049",
					"muzzle_missile_050",
					"muzzle_missile_051",
					"muzzle_missile_052",
					"muzzle_missile_053",
					"muzzle_missile_054",
					"muzzle_missile_055",
					"muzzle_missile_056",
					"muzzle_missile_057",
					"muzzle_missile_058",
					"muzzle_missile_059",
					"muzzle_missile_060",
					"muzzle_missile_061",
					"muzzle_missile_062",
					"muzzle_missile_063",
					"muzzle_missile_064",
                },
                Scope = "muzzle_missile_052",
            },
			Targeting = Other_Flare_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "Flare Launcher",
                DeviateShotAngle = 10f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                NpcSafe = false,
                ScanTrackOnly = false,
                Ui = Other_Flare_Hardpoint_Ui,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,
                HardWare = new HardwareDef
                {
                    InventorySize = 0.396f,
                    IdlePower = 0.32f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 240,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 0, // Instant box swap; DelayAfterBurst paces the flares.
                    MagsToLoad = 1, // One 30-flare box at a time.
                    ShotsInBurst = 16, // Bursts of 16, then DelayAfterBurst: the pacing of the old 4 x Decoy Flare x4 reload (owner, 2026-11-17).
                    DelayAfterBurst = 1200, // 20 s, the old reload time.
                    FireFull = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = false,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_FlareSparks",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 1000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] {
                FlareBoxWC, FireworkBaseWC, FireworkRainbowWC, FireworkBlueWC, FireworkGreenWC, FireworkRedWC, FireworkPinkWC, FireworkYellowWC, 
            },
        };
        WeaponDefinition SmallFlareWC => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] {
                    new MountPointDef {
                        SubtypeId = "SmallFlareLauncher",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                 },
                Muzzles = new[] {
                    "muzzle_missile_033",
					"muzzle_missile_034",
					"muzzle_missile_035",
					"muzzle_missile_036",
					"muzzle_missile_037",
					"muzzle_missile_038",
					"muzzle_missile_039",
					"muzzle_missile_040",
					"muzzle_missile_041",

                },
                Ejector = "",
                Scope = "muzzle_missile_037",
            },
			Targeting = Other_Flare_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "Flare Launcher",
                DeviateShotAngle = 5f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                NpcSafe = false,
                ScanTrackOnly = false,
                Ui = Other_Flare_Hardpoint_Ui,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,
                HardWare = new HardwareDef
                {
                    InventorySize = 0.132f,
                    IdlePower = 0.25f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 140,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 0, // Instant box swap; DelayAfterBurst paces the flares.
                    MagsToLoad = 1, // One 30-flare box at a time.
                    ShotsInBurst = 8, // Bursts of 8, then DelayAfterBurst: the pacing of the old 2 x Decoy Flare x4 reload (owner, 2026-11-17).
                    DelayAfterBurst = 600, // 10 s, the old reload time.
                    FireFull = true,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = false,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_FlareSparks",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 1000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] {
                FlareBoxWC, FireworkBaseWC, FireworkRainbowWC, FireworkBlueWC, FireworkGreenWC, FireworkRedWC, FireworkPinkWC, FireworkYellowWC, 
            },
        };

        // Flare launchers fire on their own: WeaponCore targets smart projectiles locked onto this grid
        // (DisableSupportingPD in Other_Flare_Hardpoint_Ui) and, on Auto, ignores MES fire commands.
        // Fixed weapons only auto-fire Smart ammo, hence the Smart flare rounds (FlareBoxWC, FlareWC_Smart).
        // LockedSmartOnly stays false: it is inverted in WeaponCore's AcquireProjectile (GVK-Settings#696).
        private TargetingDef Other_Flare_Targeting => new TargetingDef
        {
            Threats = new[] {
                Projectiles,
            },
            SubSystems = new[] {
                Any,
            },
            ClosestFirst = true,
            IgnoreDumbProjectiles = true,
            LockedSmartOnly = false,
            MinimumDiameter = 0,
            MaximumDiameter = 0,
            MaxTargetDistance = 1000,
            MinTargetDistance = 0,
            TopTargets = 0,
            CycleTargets = 0,
            TopBlocks = 0,
            CycleBlocks = 0,
            StopTrackingSpeed = 2000,
        };

        // Fires like the player launcher (box, bursts, pauses), but only decoy flares, and stops as soon as the missile is gone.
        // FlareBox first, so MES restocks boxes; FlareClip stays loadable for prefabs still stocked with it (owner, 2026-11-26).
        private WeaponDefinition Other_Flare_NPC(WeaponDefinition weapon, string subtypeId)
        {
            weapon.Assignments.MountPoints[0].SubtypeId = subtypeId;
            // Unique name: MES looks definitions up by PartName and takes the first match, so a shared
            // name made it restock the player launcher's ammo (fireworks) instead of FlareClips.
            weapon.HardPoint.PartName = "NPC Flare Launcher";
            weapon.Targeting = Other_Flare_Targeting;
            weapon.HardPoint.AimingTolerance = 180f;
            weapon.HardPoint.NpcSafe = true;
            weapon.HardPoint.Ui = Other_Flare_Hardpoint_Ui;
            weapon.HardPoint.Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking;
            weapon.HardPoint.Loading.FireFull = false;
            weapon.Ammos = new[] {
                FlareBoxWC, FlareWC_Smart,
            };
            return weapon;
        }

        WeaponDefinition LargeFlareWC_NPC => Other_Flare_NPC(LargeFlareWC, "LargeFlareLauncher_NPC");
        WeaponDefinition SmallFlareWC_NPC => Other_Flare_NPC(SmallFlareWC, "SmallFlareLauncher_NPC");

        // Inset launchers (Warfare 3): flare launcher stats on Keen's inset model, whose muzzles differ (WeaponCore Flares.cs)
        WeaponDefinition LargeInsetFlareWC
        {
            get
            {
                var weapon = LargeFlareWC;
                weapon.Assignments.MountPoints[0].SubtypeId = "LargeInsetFlareLauncher";
                weapon.Assignments.Muzzles = new[] {
                    "muzzle_missile_001",
                    "muzzle_missile_002",
                    "muzzle_missile_003",
                    "muzzle_missile_004",
                    "muzzle_missile_005",
                    "muzzle_missile_006",
                    "muzzle_missile_007",
                    "muzzle_missile_008",
                    "muzzle_missile_009",
                    "muzzle_missile_010",
                    "muzzle_missile_011",
                    "muzzle_missile_012",
                };
                weapon.Assignments.Scope = "muzzle_missile_008";
                return weapon;
            }
        }
        WeaponDefinition SmallInsetFlareWC
        {
            get
            {
                var weapon = SmallFlareWC;
                weapon.Assignments.MountPoints[0].SubtypeId = "SmallInsetFlareLauncher";
                weapon.Assignments.Muzzles = new[] {
                    "muzzle_missile_001",
                    "muzzle_missile_002",
                    "muzzle_missile_003",
                    "muzzle_missile_004",
                    "muzzle_missile_005",
                    "muzzle_missile_006",
                };
                weapon.Assignments.Scope = "muzzle_missile_003";
                return weapon;
            }
        }
        WeaponDefinition LargeInsetFlareWC_NPC => Other_Flare_NPC(LargeInsetFlareWC, "LargeInsetFlareLauncher_NPC");
        WeaponDefinition SmallInsetFlareWC_NPC => Other_Flare_NPC(SmallInsetFlareWC, "SmallInsetFlareLauncher_NPC");
    }
}
