using VRageMath;
using System.Collections.Generic;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef.SpawnType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.ShapeDef.Shapes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.CustomScalesDef.SkipMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.AdvBillboardsDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.PatternDef.PatternModes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef.TimedSpawnDef.PointTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.Conditions;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.UpRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.FwdRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ReInitCondition;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.RelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ConditionOperators;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.StageEvents;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.GuidanceType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.ShieldDef.ShieldType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DeformDef.DeformTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef.Falloff;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef.AoeShape;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.EwarMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.EwarType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.PushPullDef.Force;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.FactionColor;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.TracerBaseDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.Texture;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.DecalDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DamageTypes.Damage;

namespace Scripts
{
	partial class Parts
	{

		private SynchronizeDef Common_Ammos_Synchronize_Full = new SynchronizeDef 
		{
			Full = true,
			PointDefense = true,
			OnHitDeath = true,
		};

		// Custom block damage. A group names blocks once, a rule pairs a group with a multiplier, and each ammo
		// lists its rules: Custom = BlockScales(CockpitNerf, PowerBuster). A block in two rules takes the later one.
		// Groups must stay above rules (static fields initialise in file order).
		private static readonly string[] Cockpits =
		{
			"LargeBlockCockpit",
			"LargeBlockCockpitSeat",
			"SmallBlockCockpit",
			"DBSmallBlockFighterCockpit",
			"CockpitOpen",
			"RoverCockpit",
			"OpenCockpitSmall",
			"OpenCockpitLarge",
			"SmallBlockCockpitIndustrial",
			"LargeBlockCockpitIndustrial",
			"BuggyCockpit",
			"RivalAIRemoteControlLarge",
			"RivalAIRemoteControlSmall",
			"SmallBlockFlushCockpit",
			"SmallBlockCapCockpit",
			"LargeBlockConsoleModuleInvertedCorner",
			"LargeBlockConsoleModuleScreens",
			"PassengerBench",
			"SmallBlockStandingCockpit",
			"LargeBlockStandingCockpit",
			"LargeBlockModularBridgeCockpit",
			"SpeederCockpit",
			"SpeederCockpitCompact",
			"LargeBlockCaptainDesk",
			"LargeBlockSuspendedControlSeat",
			"LargeBlockSuspendedControlSeatB",
			"SmallBlockSuspendedControlSeat",
			"SmallBlockSuspendedControlSeatB",
			"LargeBlockOpenSlopedCockpit",
			"LargeBlockClosedSlopedCockpit",
			"SmallBlockOpenSlopedCockpit",
			"SmallBlockClosedSlopedCockpit",
			"LargeBlockLabDeskSeat",
			"PassengerSeatLarge",
			"PassengerSeatSmall",
			"PassengerSeatSmallNew",
			"PassengerSeatSmallOffset",
		};

		private static readonly string[] PowerProducers =
		{
			// Reactors
			"LargeBlockLargeGenerator",
			"LargeBlockSmallGenerator",
			"SmallBlockLargeGenerator",
			"SmallBlockSmallGenerator",
			"LargeBlockLargeGeneratorWarfare2",
			"LargeBlockSmallGeneratorWarfare2",
			"SmallBlockLargeGeneratorWarfare2",
			"SmallBlockSmallGeneratorWarfare2",
			"ProprietaryLargeBlockLargeGenerator",
			"ProprietarySmallBlockLargeGenerator",
			// Hydrogen Engines
			"LargeHydrogenEngine",
			"SmallHydrogenEngine",
			"LargeHydrogenEngineReskin",
			"SmallHydrogenEngineReskin",
			// Batteries
			"LargeBlockBatteryBlock",
			"SmallBlockBatteryBlock",
			"SmallBlockSmallBatteryBlock",
			"LargeBlockBatteryBlockWarfare2",
			"SmallBlockBatteryBlockWarfare2",
			"LargeBlockBatteryReskin",
			"LargeBlockBatteryReskinOffset",
			"SmallBlockBatteryReskin",
			"LargeBlockPrototechBattery",
			"SmallBlockPrototechBattery",
			// Turbines & Solar
			"LargeBlockWindTurbine",
			"LargeBlockWindTurbineReskin",
			"LargeBlockSolarPanel",
			"SmallBlockSolarPanel",
			"LargeBlockColorableSolarPanel",
			"LargeBlockColorableSolarPanelCorner",
			"LargeBlockColorableSolarPanelCornerInverted",
			"SmallBlockColorableSolarPanel",
			"SmallBlockColorableSolarPanelCorner",
			"SmallBlockColorableSolarPanelCornerInverted",
		};

		private static readonly CustomBlocksDef[] CockpitNerf = Scale(Cockpits, 0.6f);
		private static readonly CustomBlocksDef[] PowerBuster = Scale(PowerProducers, 2.0f);

		private static CustomBlocksDef[] Scale(string[] subtypes, float modifier)
		{
			var rule = new CustomBlocksDef[subtypes.Length];
			for (int i = 0; i < subtypes.Length; i++)
				rule[i] = new CustomBlocksDef { SubTypeId = subtypes[i], Modifier = modifier };
			return rule;
		}

		// WC adds every entry to a dictionary, so a duplicate subtype would throw at load; later rules win instead.
		private static CustomScalesDef BlockScales(params CustomBlocksDef[][] rules)
		{
			var bySubtype = new Dictionary<string, CustomBlocksDef>();
			foreach (var rule in rules)
				foreach (var block in rule)
					bySubtype[block.SubTypeId] = block;
			var types = new CustomBlocksDef[bySubtype.Count];
			bySubtype.Values.CopyTo(types, 0);
			return new CustomScalesDef { SkipOthers = NoSkip, Types = types };
		}

		// Trails that fade in at the gun (Source/WeaponTrail/design.md): a piece of trail keeps the picture it was made with, so the first pictures do it.
		private static readonly string[] SlowStart = { "MD_TrailStart_0", "MD_TrailStart_1", "MD_TrailStart_2", "MD_TrailStart_3", "MD_TrailStart_4", "MD_TrailStart_5" };
		private static readonly string[] FastStart = { "MD_TrailStart_Whole" };
		private static readonly string[] RailStart = { "MD_TrailStart_Half" }; // its first piece begins behind the gun

		// One picture for each piece: a new piece every few ticks, "wait" empty ones first. WeaponCore goes round the list, so it has to outlast the flight (ticks).
		private static string[] FadeIn(string[] start, int every, int flight, int wait = 0)
		{
			var pictures = new string[flight / every + wait + start.Length + 1];
			for (var i = 0; i < pictures.Length; i++)
				pictures[i] = i < wait ? "MD_TrailStart_Blank" : i < wait + start.Length ? start[i - wait] : "WeaponTrail";
			return pictures;
		}

		// "near" is the width up close, thin enough to hide the square front end behind the round, which sits "back" metres ahead of it.
		private AdvBillboardsDef SoftTrail(string[] start, int every, int flight, int fade, Vector4 color, float width, float near = 0, double back = 0, int wait = 0)
		{
			var piece = new Trail
			{
				P0 = Vector(x: 0, y: 0, z: back),
				Color = color,
				Materials = FadeIn(start, every, flight, wait),
				ColorFade = true,
				DelayBetweenSpawns = (uint)every - 1,
				TimeRendered = (uint)fade,
			};
			var trails = new List<Trail>();
			if (near > 0)
			{
				AddTrail(trails, piece, near, 150);
				AddTrail(trails, piece, (float)System.Math.Sqrt(near * width), 400);
			}
			// The standard trail never gets thinner on screen than it is at 1400 times its width; an advanced one needs wider copies for that.
			var to = width * 1400;
			AddTrail(trails, piece, width, to);
			for (; to < 2000; to *= 2) AddTrail(trails, piece, to / 1000, to * 2);
			AddTrail(trails, piece, to / 1000, 0);
			return new AdvBillboardsDef { Enable = true, UseModelRotation = true, AdvTrails = trails.ToArray() };
		}

		private static void AddTrail(List<Trail> trails, Trail piece, float width, float to)
		{
			piece.Width = width;
			piece.MinViewDistance = trails.Count > 0 ? trails[trails.Count - 1].MaxViewDistance : 0;
			piece.MaxViewDistance = to;
			trails.Add(piece);
		}

		private DecalDef Common_Ammos_Decals_GunBullet = new DecalDef
		{
			MaxAge = 3600,
			Map = new[]
			{
				new TextureMapDef { HitMaterial = "Metal", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "Glass", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "Soil", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "Wood", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "GlassOpaque", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "Stone", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "Rock", DecalMaterial = "GunBullet", },
				new TextureMapDef { HitMaterial = "Ice", DecalMaterial = "GunBullet", },
			},
		};

		private DecalDef Common_Ammos_Decals_RifleBullet = new DecalDef
		{
			MaxAge = 3600,
			Map = new[]
			{
				new TextureMapDef { HitMaterial = "Metal", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "Glass", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "Soil", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "Wood", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "GlassOpaque", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "Stone", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "Rock", DecalMaterial = "RifleBullet", },
				new TextureMapDef { HitMaterial = "Ice", DecalMaterial = "RifleBullet", },
			},
		};
	}
}
