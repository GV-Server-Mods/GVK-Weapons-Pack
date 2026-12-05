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
		
		private TargetingDef Common_Weapons_Targeting_Fixed_NoTargeting => new TargetingDef 
		{
			Threats = new[] 
			{
				Grids,
			},
			SubSystems = new[] 
			{
				Offense, Thrust, Utility, Jumping, Power, Production, Steering, Any, 
			},
			ClosestFirst = false,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MinimumDiameter = 0,
			MaximumDiameter = 0,
			MaxTargetDistance = 0,
			MinTargetDistance = 0,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 1000,
		};

		private UiDef Common_Weapons_Hardpoint_Ui_FullDisable = new UiDef 
		{
			RateOfFire = false,
			RateOfFireMin = 0.0f,
			DamageModifier = false,
			ToggleGuidance = false,
			EnableOverload = false,
			AlternateUi = false,
			DisableStatus = false,
			DisableSupportingPD = false,
			ProhibitShotDelay = false,
			ProhibitBurstCount = true,
		};
		
		private UiDef Common_Weapons_Hardpoint_Ui_ROFOnly = new UiDef 
		{
			RateOfFire = true,
			RateOfFireMin = 0.25f,
			DamageModifier = false,
			ToggleGuidance = false,
			EnableOverload = false,
			AlternateUi = false,
			DisableStatus = false,
			DisableSupportingPD = false,
			ProhibitShotDelay = false,
			ProhibitBurstCount = true,
		};

		private UiDef Common_Weapons_Hardpoint_Ui_GuidanceOnly = new UiDef 
		{
			RateOfFire = false,
			RateOfFireMin = 0.0f,
			DamageModifier = false,
			ToggleGuidance = true,
			EnableOverload = false,
			AlternateUi = false,
			DisableStatus = false,
			DisableSupportingPD = true,
			ProhibitShotDelay = false,
			ProhibitBurstCount = true,
		};

		private AiDef Common_Weapons_Hardpoint_Ai_BasicTurret = new AiDef 
		{
			TrackTargets = true,
			TurretAttached = true,
			TurretController = true,
			PrimaryTracking = true,
			LockOnFocus = false,
			SuppressFire = false,
			OverrideLeads = false,
			DefaultLeadGroup = 1,
			TargetGridCenter = false,
			PainterUseMaxTargeting = true,
            UseLimitlessPDSolver = false,
        };

		private AiDef Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking = new AiDef 
		{
			TrackTargets = true,
			TurretAttached = false,
			TurretController = false,
			PrimaryTracking = false,
			LockOnFocus = false,
			SuppressFire = false,
			OverrideLeads = true,
			DefaultLeadGroup = 0,
			TargetGridCenter = false,
			PainterUseMaxTargeting = true,
            UseLimitlessPDSolver = false,
        };

		private AiDef Common_Weapons_Hardpoint_Ai_FullDisable = new AiDef 
		{
			TrackTargets = false,
			TurretAttached = false,
			TurretController = false,
			PrimaryTracking = false,
			LockOnFocus = false,
			SuppressFire = false,
			OverrideLeads = false,
			DefaultLeadGroup = 2,
			TargetGridCenter = false,
			PainterUseMaxTargeting = true,
            UseLimitlessPDSolver = false,
        };

		private OtherDef Common_Weapons_Hardpoint_Other_NoRestrictionRadius = new OtherDef 
		{
			ConstructPartCap = 0,
			RotateBarrelAxis = 0,
			AllowScopeOutsideObb = false,
			DisableLosCheck = false,
			NoVoxelLosCheck = false,
			Debug = false,
			RestrictionRadius = 0,
			CheckInflatedBox = false,
			CheckForAnyWeapon = false,
			ProhibitLGTargeting = false,
			ProhibitSGTargeting = false,
			ProhibitSubsystemChanges = false,
		};

		private OtherDef Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck = new OtherDef 
		{
			ConstructPartCap = 0,
			RotateBarrelAxis = 0,
			AllowScopeOutsideObb = false,
			DisableLosCheck = true,
			NoVoxelLosCheck = true,
			Debug = false,
			RestrictionRadius = 0,
			CheckInflatedBox = false,
			CheckForAnyWeapon = false,
			ProhibitLGTargeting = false,
			ProhibitSGTargeting = false,
			ProhibitSubsystemChanges = false,
		};

		private OtherDef Common_Weapons_Hardpoint_Other_Handhelds = new OtherDef 
		{
			ConstructPartCap = 0,
			RotateBarrelAxis = 0,
			AllowScopeOutsideObb = true,
			DisableLosCheck = true,
			NoVoxelLosCheck = true,
			Debug = false,
			RestrictionRadius = 0,
			CheckInflatedBox = false,
			CheckForAnyWeapon = false,
			ProhibitLGTargeting = false,
			ProhibitSGTargeting = false,
			ProhibitSubsystemChanges = false,
		};

	}
}