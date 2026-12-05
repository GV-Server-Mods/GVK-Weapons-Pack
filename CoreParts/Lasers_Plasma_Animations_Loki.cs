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
        

        private AnimationDef Lasers_Plasma_Animations_Loki => new AnimationDef
        {

            EventParticles = new Dictionary<PartAnimationSetDef.EventTriggers, EventParticle[]>
            {
                [PreFire] = new[]{
                       new EventParticle
                       {
                           EmptyNames = Names("muzzle_missile_1"),
                           MuzzleNames = Names("muzzle_missile_1"),
                           StartDelay = 0,
                           LoopDelay = 0,
                           ForceStop = false,
                           Particle = new ParticleDef
                           {
                               Name = "MD_PlasmaPreFire",
                               Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                               Extras = new ParticleOptionDef
                               {
                                   Loop = false,
                                   Restart = false,
                                   MaxDistance = 1000,
                                   MaxDuration = 1120,
                                   Scale = 1,
                               }
                           }
                       },
                   },
            },

        };
    }
}
