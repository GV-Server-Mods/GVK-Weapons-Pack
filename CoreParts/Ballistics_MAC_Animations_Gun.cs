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
        

        private AnimationDef LargeRailgunAnimation => new AnimationDef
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
						    Name = "MD_MAC_Muzzle_Flash",
						    Extras = new ParticleOptionDef
						    {
							   Loop = false,
							   Restart = false,
							   MaxDistance = 3000,
							   MaxDuration = 360,
							   Scale = 1,
						    }
					    }
				    },
			    },
            },
        };
    }
}
