using System.Collections.Generic;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AnimationDef;
using static Scripts.Structure.WeaponDefinition.AnimationDef.PartAnimationSetDef.EventTriggers;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove.MoveType;
using static Scripts.Structure.WeaponDefinition.AnimationDef.RelMove;

namespace Scripts
{
    partial class Parts
    {
        private AnimationDef AryxRailgunAnims => new AnimationDef
        {

            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]{
				    new EventParticle
				    {
					    EmptyNames = Names("muzzle_projectile_1"),
					    MuzzleNames = Names("muzzle_projectile_1"),
					    StartDelay = 0,
					    LoopDelay = 0,
					    ForceStop = false,
					    Particle = new ParticleDef
					    {
						    Name = "Aryx_Railgun_windup_effect",
						    Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
						    Extras = new ParticleOptionDef
						    {
							    Loop = true,
							    Restart = false,
							    MaxDistance = 1000,
							    MaxDuration = 120,
							    Scale = 1,
							}
						}
					},
				},
            },
        };

        private AnimationDef SmallRailgunAnimation => new AnimationDef
        {
            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]{
				   new EventParticle
				   {
					   EmptyNames = Names("barrel_001"),
					   MuzzleNames = Names("barrel_001"),
					   StartDelay = 0,
					   LoopDelay = 0,
					   ForceStop = false,
					   Particle = new ParticleDef
					   {
						   Name = "Muzzle_Flash_RailgunSmall2",
						   Color = Color(red: 25, green: 25, blue: 25, alpha: 1),
						   Extras = new ParticleOptionDef
						   {
							   Loop = false,
							   Restart = false,
							   MaxDistance = 1000,
							   MaxDuration = 30,
							   Scale = 1,
						    }
					    }
				    },
			    },
            },

        };
    }
}