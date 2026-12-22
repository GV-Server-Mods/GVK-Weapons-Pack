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
        WeaponDefinition ElitePistolGun => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "ElitePistolItem",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        IconName = ""
                    },                   
                 },
                Muzzles = new[] 
				{
                    "muzzle_projectile",

                },
                Ejector = "Shell_Casings",
                Scope = "",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Elite Pistol",
                DeviateShotAngle = 0.5f, // halved (owner, 2026-12-22)
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 1f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = HandWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_Handhelds,
                Loading = new LoadingDef
                {
                    RateOfFire = 200,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 84,
                    MagsToLoad = 1,
                    ShotsInBurst = 1,
                    DelayAfterBurst = 10,

                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "WepPlayPistolShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "WepPistolReloadShort",
                    NoAmmoSound = "WepPistolNoAmmo",
                    FireSoundEndDelay = 120,
                    FireSoundNoBurst = true,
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
                            Scale = 1f, // 2x: at 0.5 the flash looked comically small (owner, 2026-12-22)
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                ElitePistol_Ammo, 
            },
        };
    }
}
