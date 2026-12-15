// Kharak Arsenal (hub GVK-Settings#864): the public weapons mod and GVK_Weapons share one set of WeaponCore values,
// sounds and particles, and Kharak's ModAdjuster patch (GVK_Settings) puts Kharak's parts and names back on its blocks.
// Finds the two repos as tools/mod_sources.js does (KHARAK_ARSENAL_DIR, GVK_SETTINGS_DIR, or beside this repo).
// Run: node tests/test_arsenal_parity.js
'use strict';
const fs = require('fs');
const path = require('path');
const SP = require('../studio/source_pipeline.js');
const MS = require('../tools/mod_sources.js');

let passed = 0, failed = 0;
function check(label, ok, detail) {
  if (ok) { passed++; console.log('  PASS  ' + label); }
  else { failed++; console.log('  FAIL  ' + label + (detail === undefined ? '' : ': ' + JSON.stringify(detail))); }
}

const src = MS.load();
const built = SP.buildStudioData(src.cs, src.sbc, {}, src.extraMods);
check('GVK_Weapons and Kharak Arsenal build with no errors (shared helpers and ammo identical, no block in both)',
  built.errors.length === 0, built.errors);

const player = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_SentinelTurret');
const npc = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_SentinelTurret_NPC');
check('the player Sentinel comes from Kharak Arsenal, the NPC Sentinel from GVK_Weapons',
  player && player.mod === 'Kharak Arsenal' && npc && !npc.mod, [player && player.mod, npc && npc.mod]);
check('the hidden legacy SentinelTurret is not a Studio weapon of its own (hub GVK-Settings#869)',
  !built.weapons.some((w) => w.subtypeId === 'SentinelTurret'), built.weapons.filter((w) => w.subtypeId === 'SentinelTurret').length);
const proto = (w) => (w.components || []).filter((c) => c.name === 'PrototechMachinery').reduce((n, c) => n + c.count, 0);
// parseAll's weapon name is the WeaponCore PartName
const partOf = (cs, sub) => (SP.parseAll(cs).weapons.find((w) => w.subtypeIds.includes(sub)) || {}).name;
const parts = [partOf(src.extraMods[0].cs, 'KharakArsenal_SentinelTurret'), partOf(src.cs, 'KharakArsenal_SentinelTurret_NPC'), partOf(src.cs, 'SentinelTurret'),
  partOf(src.cs, 'KharakArsenal_SentinelTurret'), partOf(src.extraMods[0].cs, 'SentinelTurret')];
check('every Sentinel id is WeaponCore part "Sentinel Turret": KharakArsenal_SentinelTurret in Kharak Arsenal, KharakArsenal_SentinelTurret_NPC and the legacy SentinelTurret on one GVK_Weapons definition, and no id in both mods',
  parts[0] === 'Sentinel Turret' && parts[1] === 'Sentinel Turret' && parts[2] === 'Sentinel Turret' && parts[3] === undefined && parts[4] === undefined, parts);
const mounts = (SP.parseAll(src.cs).weapons.find((w) => w.subtypeIds.includes('KharakArsenal_SentinelTurret_NPC')) || {}).subtypeIds || [];
check('the NPC Sentinel definition mounts KharakArsenal_SentinelTurret_NPC and the legacy SentinelTurret once each',
  mounts.filter((s) => s === 'KharakArsenal_SentinelTurret_NPC').length === 1 && mounts.filter((s) => s === 'SentinelTurret').length === 1, mounts);
const gatlingSbc = src.sbc.cubeBlocks['CubeBlocks_Ballistics_Gatlings.sbc'];
const legacy = SP.parseCubeBlocks(gatlingSbc).SentinelTurret;
const legacyText = (gatlingSbc.match(/<Definition\b(?:(?!<\/Definition>)[\s\S])*?<SubtypeId>SentinelTurret<\/SubtypeId>[\s\S]*?<\/Definition>/) || [''])[0];
check('the legacy SentinelTurret has Kharak\'s parts and 81 s weld, is not Public and its name leaves out "Sentinel" (no G-menu search for "sentinel" lists it, hub GVK-Settings#869)',
  legacy && legacy.displayName === '*Gatling* Legacy Turret' && proto(legacy) === 3 && legacy.buildTimeSeconds === 81 &&
  /<GuiVisible>false<\/GuiVisible>/.test(legacyText) && /<Public>false<\/Public>/.test(legacyText),
  legacy && [legacy.displayName, proto(legacy), legacy.buildTimeSeconds, legacyText.length]);
// The game's G-menu text search lists every Public, enabled block whose name matches, whatever its GuiVisible or variant group
// (MyGuiScreenToolbarConfigBase.AddCubeDefinitionsToBlocks). Kharak's names are the ModAdjuster patch's.
{
  const patchNames = {};
  for (const m of src.sbc.modAdjuster.join('\n').matchAll(/<SubtypeId>([^<]+)<\/SubtypeId>[\s\S]*?<DisplayName>([^<]*)<\/DisplayName>/g)) patchNames[m[1]] = m[2];
  const searchable = [];
  for (const files of [src.sbc.cubeBlocks, src.extraMods[0].cubeBlocks]) {
    for (const text of Object.values(files)) {
      for (const m of text.matchAll(/<Definition\b[^>]*>(?:(?!<\/Definition>)[\s\S])*?<\/Definition>/g)) {
        const sub = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || [])[1];
        const name = patchNames[sub] || (m[0].match(/<DisplayName>([^<]*)<\/DisplayName>/) || [])[1] || '';
        if (/sentinel/i.test(name) && !/<Public>false<\/Public>/.test(m[0]) && !/<Enabled>false<\/Enabled>/.test(m[0])) searchable.push(sub);
      }
    }
  }
  // Every _NPC gun stays Public: Block Restrictions bans it for players and removes and refunds a captured one (owner, 2026-12-13).
  check('a G-menu search for "sentinel" lists the player Sentinel and the NPC Sentinel like every other NPC gun, and not the legacy block',
    searchable.slice().sort().join() === 'KharakArsenal_SentinelTurret,KharakArsenal_SentinelTurret_NPC', searchable);
  const groups = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockVariantGroups.sbc'), 'utf8');
  const gatlings = (groups.match(/Subtype="GVK_Ballistics_Gatlings"[\s\S]*?<\/BlockVariantGroup>/) || [''])[0];
  check('the Gatlings variant group lists the player Sentinel and neither the legacy nor the NPC block',
    /Subtype="KharakArsenal_SentinelTurret"/.test(gatlings) && !/Subtype="SentinelTurret"/.test(gatlings) && !/_NPC"/.test(gatlings), gatlings.length);
}
check('Kharak\'s patch gives the player Sentinel 3 PrototechMachinery, 81 s weld and its Kharak name',
  player && proto(player) === 3 && player.buildTimeSeconds === 81 && player.displayName === '*Gatling* Sentinel Turret',
  player && [proto(player), player.buildTimeSeconds, player.displayName]);

// Kharak Arsenal's own block, before the patch: vanilla parts only and a plain public name
const arsenalBlocks = {};
for (const t of Object.values(src.extraMods[0].cubeBlocks)) Object.assign(arsenalBlocks, SP.parseCubeBlocks(t));
const vanilla = new Set(['SteelPlate', 'Construction', 'SmallTube', 'LargeTube', 'Motor', 'Computer', 'MetalGrid',
  'InteriorPlate', 'BulletproofGlass', 'Display', 'Girder', 'PowerCell', 'RadioCommunication', 'Detector', 'Medical',
  'GravityGenerator', 'Reactor', 'Thrust', 'SolarCell', 'Superconductor', 'Explosives', 'ZoneChip']);
const offList = Object.values(arsenalBlocks).flatMap((b) => b.components.filter((c) => !vanilla.has(c.name)).map((c) => b.subtypeId + ' ' + c.name));
check('Kharak Arsenal blocks use vanilla components only', offList.length === 0, offList);
check('Kharak Arsenal blocks have no category prefix in their names',
  Object.values(arsenalBlocks).every((b) => !/^\*/.test(b.displayName)), Object.values(arsenalBlocks).map((b) => b.displayName));

// The merge refuses a shared ammo whose values differ between the mods
const changed = Object.assign({}, src.extraMods[0], { cs: Object.assign({}, src.extraMods[0].cs) });
const ammoFile = Object.keys(changed.cs).find((f) => changed.cs[f].includes('AmmoDef NATO_25x184mm'));
changed.cs[ammoFile] = changed.cs[ammoFile].replace('BaseDamage = 100f', 'BaseDamage = 101f');
const drift = SP.buildStudioData(src.cs, src.sbc, {}, [changed]);
check('a Kharak Arsenal ammo that differs from GVK_Weapons is an error',
  drift.errors.some((e) => /NATO_25x184mm differs from GVK_Weapons/.test(e)), drift.errors);

// Sounds, particles and transparent materials both mods define: same id, same text (the later mod in the load order wins)
function definitions(root) {
  const out = {};
  const walk = (dir) => {
    for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
      const p = path.join(dir, f.name);
      if (f.isDirectory()) walk(p);
      else if (/\.sbc$/.test(f.name)) {
        const text = fs.readFileSync(p, 'utf8').replace(/\r\n/g, '\n');
        for (const m of text.matchAll(/<(Sound|ParticleEffect|TransparentMaterial)\b[^>]*>[\s\S]*?<\/\1>/g)) {
          // Sounds and materials: <SubtypeId>; particle effects: <Id Type="..." Subtype="..."/>
          const id = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || m[0].match(/<Id\b[^>]*\bSubtype="([^"]+)"/) || [])[1];
          if (id) out[m[1] + '/' + id] = m[0].replace(/\s+/g, ' ');
        }
      }
    }
  };
  walk(path.join(root, 'Content', 'Data'));
  return out;
}
const ours = definitions(path.join(__dirname, '..'));
const theirs = definitions(src.roots.arsenal);
const shared = Object.keys(theirs).filter((id) => ours[id]);
check('Kharak Arsenal defines the Sentinel\'s sounds, particles and material', shared.length >= 7, Object.keys(theirs));
const differ = shared.filter((id) => ours[id] !== theirs[id]);
check(`the ${shared.length} sounds, particles and materials both mods define are identical`, differ.length === 0, differ);

console.log(`\n${passed} checks passed${failed ? `, ${failed} failed` : ''}`);
process.exit(failed ? 1 : 0);
