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

namespace Scripts {   
    partial class Parts {

        WeaponDefinition Other_Warheads_RegularWarhead_LG_Weapon => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "LargeWarhead",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 1f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "LargeExplosiveBarrel",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 1f,
                        IconName = ""
                    },
                },
                Muzzles = new[] 
				{
                    "",
                },
                Ejector = "",
                Scope = "",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Large Warhead",
                AimLeadingPrediction = Off,
                NpcSafe = true,
                ScanTrackOnly = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 0.1f,
                    IdlePower = 0.25f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                    CriticalReaction = new CriticalDef
                    {
                        Enable = true,
                        DefaultArmedTimer = 600,
                        PreArmed = false,
                        TerminalControls = true,
                        AmmoRound = "Other_Warheads_RegularWarhead_LG_Ammo",
                    },
				},
                Other = new OtherDef
				{
					ConstructPartCap = 0,
					DisableLosCheck = true,
					NoVoxelLosCheck = true,
					Debug = false,
					RestrictionRadius = 0,
					CheckInflatedBox = false,
					CheckForAnyWeapon = false,
				},
                Loading = new LoadingDef
				{
					RateOfFire = 60,
					BarrelsPerShot = 1,
					TrajectilesPerBarrel = 1,
					ReloadTime = 1,
					MagsToLoad = 1,
					MaxActiveProjectiles = 1,
					MaxReloads = 1,
				},
            },
            Ammos = new[] {
                Other_Warheads_RegularWarhead_LG_Ammo,
				Other_Warheads_RegularWarhead_LG_Ammo_Particle,
				Other_Warheads_RegularWarhead_LG_Ammo_Fragment,
            },
        };

 		WeaponDefinition Other_Warheads_RegularWarhead_SG_Weapon
        {
            get
            {
                var weapon = Other_Warheads_RegularWarhead_LG_Weapon;
                weapon.Assignments.MountPoints[0].SubtypeId = "SmallWarhead";
                weapon.Assignments.MountPoints[1].SubtypeId = "SmallExplosiveBarrel";
				weapon.HardPoint.PartName = "Small Warhead";
                weapon.Ammos = new[]
                {
					Other_Warheads_RegularWarhead_SG_Ammo,
					Other_Warheads_RegularWarhead_SG_Ammo_Particle,
					Other_Warheads_RegularWarhead_SG_Ammo_Fragment,
                };
                return weapon;
            }
        }
   }
}