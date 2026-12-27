// Kharak Arsenal guns (hub GVK-Settings#871): GVK_Weapons is their only source. Kharak Arsenal, the public mod, is
// generated from this repo by its tools/Export-FromServerPack.ps1 and never loads on Kharak. These checks cover the
// Kharak copies here: the player block, the NPC copy and the hidden legacy blocks of the Sentinel, the Avenger, the Thor,
// the Anubis and the Osiris.
// Run: node tests/test_arsenal_source.js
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
const built = SP.buildStudioData(src.cs, src.sbc, {});
check('GVK_Weapons builds with no errors', built.errors.length === 0, built.errors);

const player = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_SentinelTurret');
const npc = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_SentinelTurret_NPC');
check('the Studio lists the player and the NPC Sentinel', !!player && !!npc);
check('the hidden legacy SentinelTurret is not a Studio weapon of its own (hub GVK-Settings#869)',
  !built.weapons.some((w) => w.subtypeId === 'SentinelTurret'), built.weapons.filter((w) => w.subtypeId === 'SentinelTurret').length);

// One WeaponCore definition (PartName "Sentinel Turret") mounts all three ids, so they fight the same
const sentinels = SP.parseAll(src.cs).weapons.filter((w) => w.subtypeIds.some((s) => /SentinelTurret/.test(s)));
const mounts = sentinels.flatMap((w) => w.subtypeIds);
check('one WeaponCore definition, "Sentinel Turret", mounts the player, NPC and legacy Sentinel once each',
  sentinels.length === 1 && sentinels[0].name === 'Sentinel Turret' && mounts.slice().sort().join() ===
    'KharakArsenal_SentinelTurret,KharakArsenal_SentinelTurret_NPC,SentinelTurret',
  sentinels.map((w) => [w.name, w.subtypeIds]));

// Kharak's Sentinel reloads instead of bursting (hub GVK-Settings#904): bursts longer than its 30-round box run in
// WeaponCore's shot-delay mode, which keeps the firing effects on through the pause. Kharak Arsenal swaps in the
// _Public block (its public-changes.psd1 Members), which fires the vanilla 140-round box the same way.
const gatlingCs = Object.values(src.cs).join('\n');
const loading = (name) => {
  const m = gatlingCs.match(new RegExp('LoadingDef ' + name + ' = new LoadingDef\\s*\\{([^}]*)\\}'));
  const field = (f) => m && Number((m[1].match(new RegExp('\\b' + f + '\\s*=\\s*(\\d+)')) || [])[1]);
  return m && { rof: field('RateOfFire'), spin: field('BarrelSpinRate'), reload: field('ReloadTime'), burst: field('ShotsInBurst'),
    delay: field('DelayAfterBurst'), mags: field('MagsToLoad') };
};
const kharakLoading = loading('Ballistics_Gatlings_Sentinel_Loading');
const publicLoading = loading('Ballistics_Gatlings_Sentinel_Loading_Public');
check('the Sentinel on Kharak loads 4 boxes, then reloads for 192 ticks, with no bursts (hub GVK-Settings#904)',
  /Loading = Ballistics_Gatlings_Sentinel_Loading,/.test(gatlingCs) && kharakLoading && kharakLoading.reload === 192 && kharakLoading.burst === 0 && kharakLoading.delay === 0 && kharakLoading.mags === 4,
  kharakLoading);
check('Kharak Arsenal\'s Sentinel block loads 1 box, then reloads for 182 ticks, with no bursts (hub GVK-Settings#909)',
  publicLoading && publicLoading.burst === 0 && publicLoading.delay === 0 && publicLoading.reload === 182 && publicLoading.mags === 1,
  publicLoading);
// One 140-round box per load, so a short inventory can't make a longer run. The barrels spin down in a reload over
// 60 ticks and take 9 ticks to spin up; the reload starts the tick after the last shot, so 182 + 1 + 9 = 192 ticks (3.2 s).
const WM = require('../studio/wc_math.js');
const publicFire = WM.simulateFire({ rof: publicLoading.rof, magSize: 140, mags: publicLoading.mags, reloadTicks: publicLoading.reload,
  barrelSpin: true, trace: 6000,
  spinStepTicks: WM.barrelSpinStepTicks({ rof: publicLoading.rof, barrelSpinRate: publicLoading.spin, muzzleCount: 1 }) });
const publicRuns = [], publicGaps = [];
for (let i = 1, n = 1; i < publicFire.trace.length; i++) {
  const gap = publicFire.trace[i] - publicFire.trace[i - 1];
  if (gap > 2) { publicRuns.push(n); publicGaps.push(gap); n = 1; } else n++;
}
check('Kharak Arsenal\'s Sentinel fires every burst as exactly 140 rounds, then pauses 192 ticks (tick replica, 25+ bursts)',
  publicRuns.length >= 25 && publicRuns.every((r) => r === 140) && publicGaps.every((g) => g === 192),
  publicRuns.slice(0, 8).join(' ') + ' / ' + publicGaps.slice(0, 8).join(' '));
// AmmoConstants.GetShotsPerSecond counts (shots - 1) x ticks per shot + ReloadTime per load. It leaves out the reload's
// start tick and the 9-tick spin-up, so the terminal reads 2.2% above the real rate (1,096 against 1,072 a minute).
const terminalPerSec = 140 / ((139 * Math.floor(3600 / publicLoading.rof) + publicLoading.reload) / 60);
check('the terminal shows the Sentinel 10 ticks a load faster than it fires (2.2% high, tick replica)',
  Math.abs(terminalPerSec / publicFire.roundsPerSec - 470 / 460) < 0.001, [terminalPerSec * 60, publicFire.roundsPerSec * 60]);

const proto = (b) => (b.components || []).filter((c) => c.name === 'PrototechMachinery').reduce((n, c) => n + c.count, 0);
const gatlingSbc = src.sbc.cubeBlocks['CubeBlocks_Ballistics_Gatlings.sbc'];
const blocks = SP.parseCubeBlocks(gatlingSbc);
const defText = (sub) => (gatlingSbc.match(new RegExp('<Definition\\b(?:(?!</Definition>)[\\s\\S])*?<SubtypeId>' + sub +
  '</SubtypeId>[\\s\\S]*?</Definition>')) || [''])[0];
const pb = blocks.KharakArsenal_SentinelTurret;
check('the player Sentinel has Kharak\'s 3 PrototechMachinery, 81 s weld and Kharak name, and is hidden from the vanilla tabs',
  pb && proto(pb) === 3 && pb.buildTimeSeconds === 81 && pb.displayName === '*Gatling* Sentinel Turret' &&
    /<GuiVisible>false<\/GuiVisible>/.test(defText('KharakArsenal_SentinelTurret')),
  pb && [proto(pb), pb.buildTimeSeconds, pb.displayName]);
const legacy = blocks.SentinelTurret;
const legacyText = defText('SentinelTurret');
check('the legacy SentinelTurret has Kharak\'s parts and 81 s weld, is not Public and its name leaves out "Sentinel" (hub GVK-Settings#869)',
  legacy && legacy.displayName === '*Gatling* Legacy Turret' && proto(legacy) === 3 && legacy.buildTimeSeconds === 81 &&
  /<GuiVisible>false<\/GuiVisible>/.test(legacyText) && /<Public>false<\/Public>/.test(legacyText),
  legacy && [legacy.displayName, proto(legacy), legacy.buildTimeSeconds, legacyText.length]);
const blueprintClasses = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlueprintClasses.sbc'), 'utf8');
check('the assembler\'s Large Blocks tab queues the player Sentinel',
  /Class="LargeBlocks" BlueprintSubtypeId="LargeMissileTurret\/KharakArsenal_SentinelTurret"/.test(blueprintClasses));

// The game's G-menu text search lists every Public, enabled block whose name matches, whatever its GuiVisible or variant
// group (MyGuiScreenToolbarConfigBase.AddCubeDefinitionsToBlocks).
{
  const searchable = [];
  for (const text of Object.values(src.sbc.cubeBlocks)) {
    for (const m of text.matchAll(/<Definition\b[^>]*>(?:(?!<\/Definition>)[\s\S])*?<\/Definition>/g)) {
      const sub = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || [])[1];
      const name = (m[0].match(/<DisplayName>([^<]*)<\/DisplayName>/) || [])[1] || '';
      if (/sentinel/i.test(name) && !/<Public>false<\/Public>/.test(m[0]) && !/<Enabled>false<\/Enabled>/.test(m[0])) searchable.push(sub);
    }
  }
  // Every _NPC gun stays Public: Block Restrictions bans it for players and removes and refunds a captured one (owner, 2026-12-13).
  check('a G-menu search for "sentinel" lists the player Sentinel and the NPC Sentinel like every other NPC gun, and not the legacy block',
    searchable.slice().sort().join() === 'KharakArsenal_SentinelTurret,KharakArsenal_SentinelTurret_NPC', searchable);
  const groups = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockVariantGroups.sbc'), 'utf8');
  const gatlings = (groups.match(/Subtype="GVK_Ballistics_Gatlings"[\s\S]*?<\/BlockVariantGroup>/) || [''])[0];
  check('the Gatlings variant group lists the player Sentinel and neither the legacy nor the NPC block',
    /Subtype="KharakArsenal_SentinelTurret"/.test(gatlings) && !/Subtype="SentinelTurret"/.test(gatlings) && !/_NPC"/.test(gatlings), gatlings.length);
  const categories = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockCategories.sbc'), 'utf8');
  check('no G-menu tab lists a Sentinel on its own (it sits inside its Gatlings group)', !/SentinelTurret/.test(categories));
}

// The Avenger (hub GVK-Settings#868): KharakArsenal_AvengerTurret and its NPC copy, and a hidden legacy block on the old player id.
// The old NPC id has none: NPC content moves to the new ids with no backwards compatibility (owner, 2026-12-13).
{
  const OLD = ['GVK_AvengerGatlingTurret'];
  const player = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_AvengerTurret');
  const npc = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_AvengerTurret_NPC');
  check('the Studio lists the player and the NPC Avenger, and not the legacy Avenger',
    !!player && !!npc && !built.weapons.some((w) => OLD.includes(w.subtypeId)));

  // Four WeaponCore definitions (sight, pod drive, left and right gun) each mount all three ids once, so they fight the same
  const defs = SP.parseAll(src.cs).weapons.filter((w) => w.subtypeIds.some((s) => /Avenger/.test(s)));
  const want = ['GVK_AvengerGatlingTurret', 'KharakArsenal_AvengerTurret', 'KharakArsenal_AvengerTurret_NPC'].join();
  check('the Avenger\'s four WeaponCore definitions each mount the player, NPC and legacy ids once',
    defs.length === 4 && defs.every((w) => w.subtypeIds.slice().sort().join() === want), defs.map((w) => [w.name, w.subtypeIds]));

  const pb = blocks.KharakArsenal_AvengerTurret;
  check('the player Avenger has Kharak\'s 6 PrototechMachinery, 142 s weld and Kharak name, and is hidden from the vanilla tabs',
    pb && proto(pb) === 6 && pb.buildTimeSeconds === 142 && pb.displayName === '*Gatling* Avenger Turret' &&
      /<GuiVisible>false<\/GuiVisible>/.test(defText('KharakArsenal_AvengerTurret')) && !/Consty/.test(defText('KharakArsenal_AvengerTurret')),
    pb && [proto(pb), pb.buildTimeSeconds, pb.displayName]);
  for (const sub of OLD) {
    const b = blocks[sub];
    const text = defText(sub);
    check(`the legacy ${sub} keeps Kharak's parts and weld, is not Public and its name leaves out "Avenger"`,
      b && proto(b) === 6 && b.buildTimeSeconds === 142 && !/avenger/i.test(b.displayName) &&
        /<GuiVisible>false<\/GuiVisible>/.test(text) && /<Public>false<\/Public>/.test(text),
      b && [b.displayName, proto(b), b.buildTimeSeconds]);
  }
  check('no block keeps the old NPC id GVK_AvengerGatlingTurret_NPC', !blocks.GVK_AvengerGatlingTurret_NPC);
  check('the assembler\'s Large Blocks tab queues the player Avenger and not the old id',
    /Class="LargeBlocks" BlueprintSubtypeId="ConveyorSorter\/KharakArsenal_AvengerTurret"/.test(blueprintClasses) &&
      !/GVK_AvengerGatlingTurret/.test(blueprintClasses));

  const searchable = [];
  for (const text of Object.values(src.sbc.cubeBlocks)) {
    for (const m of text.matchAll(/<Definition\b[^>]*>(?:(?!<\/Definition>)[\s\S])*?<\/Definition>/g)) {
      const sub = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || [])[1];
      const name = (m[0].match(/<DisplayName>([^<]*)<\/DisplayName>/) || [])[1] || '';
      if (/avenger/i.test(name) && !/<Public>false<\/Public>/.test(m[0]) && !/<Enabled>false<\/Enabled>/.test(m[0])) searchable.push(sub);
    }
  }
  check('a G-menu search for "avenger" lists the player and the NPC Avenger, and no legacy block',
    searchable.slice().sort().join() === 'KharakArsenal_AvengerTurret,KharakArsenal_AvengerTurret_NPC', searchable);
  const groups = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockVariantGroups.sbc'), 'utf8');
  const gatlings = (groups.match(/Subtype="GVK_Ballistics_Gatlings"[\s\S]*?<\/BlockVariantGroup>/) || [''])[0];
  check('the Gatlings variant group lists the player Avenger; no group lists an old Avenger id',
    /Subtype="KharakArsenal_AvengerTurret"/.test(gatlings) && !/GVK_AvengerGatlingTurret/.test(groups), gatlings.length);
}

// The Thor (hub GVK-Settings#876), the Hurricane until then: KharakArsenal_ThorTurret and its NPC copy, and a hidden legacy
// block on the old player id ARYXHurricaneCannon. The old NPC id ARYXHurricaneCannon_NPC has none (owner, 2026-12-13).
{
  const hcSbc = src.sbc.cubeBlocks['CubeBlocks_Ballistics_HeavyCannons.sbc'];
  const hc = SP.parseCubeBlocks(hcSbc);
  const hcText = (sub) => (hcSbc.match(new RegExp('<Definition\\b(?:(?!</Definition>)[\\s\\S])*?<SubtypeId>' + sub +
    '</SubtypeId>[\\s\\S]*?</Definition>')) || [''])[0];
  const player = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_ThorTurret');
  const npc = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_ThorTurret_NPC');
  check('the Studio lists the player and the NPC Thor, and not the legacy block',
    !!player && !!npc && !built.weapons.some((w) => /^ARYXHurricane/.test(w.subtypeId)));

  const defs = SP.parseAll(src.cs).weapons.filter((w) => w.subtypeIds.some((s) => /ThorTurret|ARYXHurricane/.test(s)));
  check('one WeaponCore definition, "Thor Turret", mounts the player, NPC and legacy ids once each, player first',
    defs.length === 1 && defs[0].name === 'Thor Turret' &&
      defs[0].subtypeIds.join() === 'KharakArsenal_ThorTurret,KharakArsenal_ThorTurret_NPC,ARYXHurricaneCannon',
    defs.map((w) => [w.name, w.subtypeIds]));
  check('no CoreParts name, PartName or particle keeps Aryx\'s Hurricane name or the dropped 305mm',
    !/AryxHurricane|"Hurricane Turret"|MD_305_|305 ?mm/.test(Object.values(src.cs).join('\n')));

  const pb = hc.KharakArsenal_ThorTurret;
  const frame = (b, sub) => (b.components || []).filter((c) => c.name === sub).reduce((n, c) => n + c.count, 0);
  check('the player Thor has Kharak\'s Prototech parts (1 Circuitry, 12 Frame), 346 s weld and Kharak name',
    pb && frame(pb, 'PrototechCircuitry') === 1 && frame(pb, 'PrototechFrame') === 12 && pb.buildTimeSeconds === 346 &&
      pb.displayName === '*H.Cannon* Thor Turret' && !/hurricane/i.test(hcText('KharakArsenal_ThorTurret')),
    pb && [pb.buildTimeSeconds, pb.displayName]);
  const legacy = hc.ARYXHurricaneCannon;
  const legacyText = hcText('ARYXHurricaneCannon');
  check('the legacy ARYXHurricaneCannon keeps Kharak\'s parts and weld, is not Public and its name leaves out "Thor" and "Hurricane"',
    legacy && frame(legacy, 'PrototechFrame') === 12 && legacy.buildTimeSeconds === 346 && !/thor|hurricane/i.test(legacy.displayName) &&
      /<GuiVisible>false<\/GuiVisible>/.test(legacyText) && /<Public>false<\/Public>/.test(legacyText),
    legacy && [legacy.displayName, legacy.buildTimeSeconds]);
  check('no block keeps the old NPC id ARYXHurricaneCannon_NPC', !hc.ARYXHurricaneCannon_NPC);
  check('the assembler\'s Large Blocks tab queues the player Thor and not the old id',
    /Class="LargeBlocks" BlueprintSubtypeId="LargeMissileTurret\/KharakArsenal_ThorTurret"/.test(blueprintClasses) &&
      !/ARYXHurricane/.test(blueprintClasses));

  const searchable = [];
  for (const text of Object.values(src.sbc.cubeBlocks)) {
    for (const m of text.matchAll(/<Definition\b[^>]*>(?:(?!<\/Definition>)[\s\S])*?<\/Definition>/g)) {
      const sub = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || [])[1];
      const name = (m[0].match(/<DisplayName>([^<]*)<\/DisplayName>/) || [])[1] || '';
      if (/thor/i.test(name) && !/<Public>false<\/Public>/.test(m[0]) && !/<Enabled>false<\/Enabled>/.test(m[0])) searchable.push(sub);
    }
  }
  check('a G-menu search for "thor" lists the player and the NPC Thor, and no legacy block',
    searchable.slice().sort().join() === 'KharakArsenal_ThorTurret,KharakArsenal_ThorTurret_NPC', searchable);
  const groups = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockVariantGroups.sbc'), 'utf8');
  const heavy = (groups.match(/Subtype="GVK_Ballistics_HeavyCannons"[\s\S]*?<\/BlockVariantGroup>/) || [''])[0];
  check('the Heavy Cannons variant group starts with the player Thor; no group lists an old Hurricane id',
    /<Blocks>\s*<Block Type="MyObjectBuilder_LargeMissileTurret" Subtype="KharakArsenal_ThorTurret"\/>/.test(heavy) && !/ARYXHurricane/.test(groups), heavy.length);
}

// The Anubis (hub GVK-Settings#866), the Apollo until then: KharakArsenal_AnubisTurret and its NPC copy on the new model, and
// a hidden legacy block on the old player id ARYXRailgunTurret. The old NPC id ARYXRailgunTurret_NPC has none (owner, 2026-12-19).
{
  const rgSbc = src.sbc.cubeBlocks['CubeBlocks_Ballistics_Railguns.sbc'];
  const rg = SP.parseCubeBlocks(rgSbc);
  const rgText = (sub) => (rgSbc.match(new RegExp('<Definition\\b(?:(?!</Definition>)[\\s\\S])*?<SubtypeId>' + sub +
    '</SubtypeId>[\\s\\S]*?</Definition>')) || [''])[0];
  const player = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_AnubisTurret');
  const npc = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_AnubisTurret_NPC');
  check('the Studio lists the player and the NPC Anubis, and not the legacy block',
    !!player && !!npc && !built.weapons.some((w) => /^ARYXRailgunTurret/.test(w.subtypeId)));

  const defs = SP.parseAll(src.cs).weapons.filter((w) => w.subtypeIds.some((s) => /AnubisTurret|ARYXRailgunTurret/.test(s)));
  check('one WeaponCore definition, "Anubis Turret", mounts the player, NPC and legacy ids once each, player first',
    defs.length === 1 && defs[0].name === 'Anubis Turret' &&
      defs[0].subtypeIds.join() === 'KharakArsenal_AnubisTurret,KharakArsenal_AnubisTurret_NPC,ARYXRailgunTurret',
    defs.map((w) => [w.name, w.subtypeIds]));
  check('no CoreParts name, PartName or particle keeps the Apollo name or Aryx\'s wind-up particle name',
    !/apollo|Aryx_Railgun_windup/i.test(Object.values(src.cs).join('\n')));

  const pb = rg.KharakArsenal_AnubisTurret;
  const part = (b, sub) => (b.components || []).filter((c) => c.name === sub).reduce((n, c) => n + c.count, 0);
  check('the player Anubis has Kharak\'s Prototech parts (1 Circuitry, 10 Frame), 165 s weld and Kharak name, on its own model',
    pb && part(pb, 'PrototechCircuitry') === 1 && part(pb, 'PrototechFrame') === 10 && pb.buildTimeSeconds === 165 &&
      pb.displayName === '*Railgun* Anubis Turret' && /GVK_AnubisTurret\.mwm/.test(rgText('KharakArsenal_AnubisTurret')) &&
      !/apollo/i.test(rgText('KharakArsenal_AnubisTurret')),
    pb && [pb.buildTimeSeconds, pb.displayName]);
  const legacy = rg.ARYXRailgunTurret;
  const legacyText = rgText('ARYXRailgunTurret');
  check('the legacy ARYXRailgunTurret keeps Kharak\'s parts and weld, is not Public and its name leaves out "Anubis" and "Apollo"',
    legacy && part(legacy, 'PrototechFrame') === 10 && legacy.buildTimeSeconds === 165 && !/anubis|apollo/i.test(legacy.displayName) &&
      /<GuiVisible>false<\/GuiVisible>/.test(legacyText) && /<Public>false<\/Public>/.test(legacyText),
    legacy && [legacy.displayName, legacy.buildTimeSeconds]);
  check('no block keeps the old NPC id ARYXRailgunTurret_NPC', !rg.ARYXRailgunTurret_NPC);
  check('the assembler\'s Large Blocks tab queues the player Anubis and not the old id',
    /Class="LargeBlocks" BlueprintSubtypeId="LargeMissileTurret\/KharakArsenal_AnubisTurret"/.test(blueprintClasses) &&
      !/ARYXRailgunTurret/.test(blueprintClasses));

  const searchable = { anubis: [], apollo: [] };
  for (const text of Object.values(src.sbc.cubeBlocks)) {
    for (const m of text.matchAll(/<Definition\b[^>]*>(?:(?!<\/Definition>)[\s\S])*?<\/Definition>/g)) {
      const sub = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || [])[1];
      const name = (m[0].match(/<DisplayName>([^<]*)<\/DisplayName>/) || [])[1] || '';
      if (/<Public>false<\/Public>/.test(m[0]) || /<Enabled>false<\/Enabled>/.test(m[0])) continue;
      for (const word of Object.keys(searchable)) if (new RegExp(word, 'i').test(name)) searchable[word].push(sub);
    }
  }
  check('a G-menu search for "anubis" lists the player and the NPC Anubis, and one for "apollo" lists nothing',
    searchable.anubis.slice().sort().join() === 'KharakArsenal_AnubisTurret,KharakArsenal_AnubisTurret_NPC' && !searchable.apollo.length,
    searchable);
  const groups = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockVariantGroups.sbc'), 'utf8');
  const railguns = (groups.match(/Subtype="GVK_Ballistics_Railguns"[\s\S]*?<\/BlockVariantGroup>/) || [''])[0];
  check('the Railguns variant group starts with the player Anubis; no group lists the legacy ARYXRailgunTurret',
    /<Blocks>\s*<Block Type="MyObjectBuilder_LargeMissileTurret" Subtype="KharakArsenal_AnubisTurret"\/>/.test(railguns) &&
      !/ARYXRailgunTurret/.test(groups), railguns.length);
}

// The Osiris (hub GVK-Settings#849), the Artemis until then: KharakArsenal_OsirisRailgun and its NPC copy, and a hidden
// legacy block on the old player id ARYXRailgun, all on the Osiris's model. The old NPC id ARYXRailgun_NPC has none. The
// NPC copy keeps its own WeaponCore definition for the NPC ammo.
{
  const rgSbc = src.sbc.cubeBlocks['CubeBlocks_Ballistics_Railguns.sbc'];
  const rg = SP.parseCubeBlocks(rgSbc);
  const rgText = (sub) => (rgSbc.match(new RegExp('<Definition\\b(?:(?!</Definition>)[\\s\\S])*?<SubtypeId>' + sub +
    '</SubtypeId>[\\s\\S]*?</Definition>')) || [''])[0];
  const player = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_OsirisRailgun');
  const npc = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_OsirisRailgun_NPC');
  check('the Studio lists the player and the NPC Osiris, and not the legacy block',
    !!player && !!npc && !built.weapons.some((w) => w.subtypeId === 'ARYXRailgun'));

  const defs = SP.parseAll(src.cs).weapons.filter((w) => w.subtypeIds.some((s) => /OsirisRailgun|^ARYXRailgun(_NPC)?$/.test(s)))
    .map((w) => [w.defName, w.name, w.subtypeIds.join()]);
  check('"Osiris Railgun" mounts the player and legacy ids, player first; OsirisRailgun_NPC mounts only the NPC id',
    JSON.stringify(defs.sort()) === JSON.stringify([['OsirisRailgun', 'Osiris Railgun', 'KharakArsenal_OsirisRailgun,ARYXRailgun'],
      ['OsirisRailgun_NPC', 'Osiris Railgun', 'KharakArsenal_OsirisRailgun_NPC']]), defs);
  check('no CoreParts member, PartName or comment keeps the Artemis name', !/artemis/i.test(Object.values(src.cs).join('\n')));

  const part = (b, sub) => (b.components || []).filter((c) => c.name === sub).reduce((n, c) => n + c.count, 0);
  const pb = rg.KharakArsenal_OsirisRailgun;
  check('the player Osiris has Kharak\'s 8 Prototech Frames, 55 s weld and Kharak name, on its own model, paired with the Ares',
    pb && part(pb, 'PrototechFrame') === 8 && pb.buildTimeSeconds === 55 && pb.displayName === '*Railgun* Osiris Gun' &&
      /Models\\GVK_OsirisRailgun\\GVK_OsirisRailgun\.mwm/.test(rgText('KharakArsenal_OsirisRailgun')) &&
      /<BlockPairName>Railgun<\/BlockPairName>/.test(rgText('KharakArsenal_OsirisRailgun')) &&
      !/artemis|ARYX Weapon/i.test(rgText('KharakArsenal_OsirisRailgun')),
    pb && [pb.buildTimeSeconds, pb.displayName]);
  const legacy = rg.ARYXRailgun;
  const legacyText = rgText('ARYXRailgun');
  check('the legacy ARYXRailgun keeps Kharak\'s parts and weld on the Osiris model, is not Public, has its own pair name and leaves out "Osiris" and "Artemis"',
    legacy && part(legacy, 'PrototechFrame') === 8 && legacy.buildTimeSeconds === 55 && !/osiris|artemis/i.test(legacy.displayName) &&
      /GVK_OsirisRailgun\.mwm/.test(legacyText) && /<BlockPairName>KharakArsenal_OsirisRailgun_Legacy<\/BlockPairName>/.test(legacyText) &&
      /<GuiVisible>false<\/GuiVisible>/.test(legacyText) && /<Public>false<\/Public>/.test(legacyText),
    legacy && [legacy.displayName, legacy.buildTimeSeconds]);
  check('no block keeps the old NPC id ARYXRailgun_NPC', !rg.ARYXRailgun_NPC);
  check('the assembler\'s Large Blocks tab queues the player Osiris and not the old id',
    /Class="LargeBlocks" BlueprintSubtypeId="ConveyorSorter\/KharakArsenal_OsirisRailgun"/.test(blueprintClasses) &&
      !/"ConveyorSorter\/ARYXRailgun"/.test(blueprintClasses));
  const categories = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockCategories.sbc'), 'utf8');
  check('the G-menu tabs list the player Osiris and never the old ids',
    (categories.match(/<string>ConveyorSorter\/KharakArsenal_OsirisRailgun<\/string>/g) || []).length === 4 &&
      !/ConveyorSorter\/ARYXRailgun(_NPC)?</.test(categories));

  const searchable = { osiris: [], artemis: [] };
  for (const text of Object.values(src.sbc.cubeBlocks)) {
    for (const m of text.matchAll(/<Definition\b[^>]*>(?:(?!<\/Definition>)[\s\S])*?<\/Definition>/g)) {
      const sub = (m[0].match(/<SubtypeId>([^<]*)<\/SubtypeId>/) || [])[1];
      const name = (m[0].match(/<DisplayName>([^<]*)<\/DisplayName>/) || [])[1] || '';
      if (/<Public>false<\/Public>/.test(m[0]) || /<Enabled>false<\/Enabled>/.test(m[0])) continue;
      for (const word of Object.keys(searchable)) if (new RegExp(word, 'i').test(name)) searchable[word].push(sub);
    }
  }
  check('a G-menu search for "osiris" lists the player and the NPC Osiris, and one for "artemis" lists nothing',
    searchable.osiris.slice().sort().join() === 'KharakArsenal_OsirisRailgun,KharakArsenal_OsirisRailgun_NPC' && !searchable.artemis.length,
    searchable);
  const groups = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'BlockVariantGroups.sbc'), 'utf8');
  const railguns = (groups.match(/Subtype="GVK_Ballistics_Railguns"[\s\S]*?<\/BlockVariantGroup>/) || [''])[0];
  check('the Railguns variant group lists the player Osiris; no group lists ARYXRailgun or ARYXRailgun_NPC',
    /Subtype="KharakArsenal_OsirisRailgun"\/>/.test(railguns) && !/Subtype="ARYXRailgun(_NPC)?"/.test(groups), railguns.length);
}

// Files, folders and model paths carry the current names (Thor, Sentinel, Anubis, Osiris, the 480mm shell); only the
// save-referenced server ids such as ARYXHurricaneCannon, ARYXRailgunTurret and ARYXRailgun keep the old ones (owner, 2026-12-20,
// hub GVK-Settings#876). The shell went back from 305mm to 480mm (owner, 2026-12-23, hub GVK-Settings#912).
{
  const root = path.join(__dirname, '..');
  const oldName = /hurricane|305mm|_305_|HeavyCannonProjectile|HeavyCannonShell|GVK_GatlingTurret|^GatlingTurret(\.blend)?$|L__Gatling_Turret|Vulcan2|apollo|artemis|Aryx_Railgun_windup_effect|^L__Railgun_Turret|^L__Railgun_Gun(_NPC)?\.png$/i;
  const named = [];
  const walk = (dir) => {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
      if (oldName.test(e.name)) named.push(path.relative(root, path.join(dir, e.name)));
      if (e.isDirectory()) walk(path.join(dir, e.name));
    }
  };
  ['Content', 'CoreParts', 'Source', 'studio', path.join('tests', 'live')].forEach((d) => walk(path.join(root, d)));
  // docs/design by its tracked files only: a local folder of review renders outside git may keep an old name
  const docs = require('child_process').execFileSync('git', ['ls-files', 'docs/design'], { cwd: root, encoding: 'utf8' });
  docs.split(/\r?\n/).filter((f) => f.split('/').some((part) => oldName.test(part))).forEach((f) => named.push(f));
  check('no file or folder in Content, CoreParts, Source, studio, docs/design or the scenarios has an old Thor (Hurricane), shell (305mm), Sentinel (GVK_GatlingTurret), Avenger (Vulcan2), Anubis (Apollo) or Osiris (Artemis) name', !named.length, named);
  const texts = [...Object.values(src.sbc.cubeBlocks), ...Object.values(src.cs),
    ...['AmmoMagazines_Ship.sbc', 'Blueprints.sbc'].map((f) => fs.readFileSync(path.join(root, 'Content', 'Data', f), 'utf8'))];
  const left = texts.join('\n').replace(/<!--[\s\S]*?-->|\/\/[^\n]*/g, '').replace(/ARYXHurricaneCannon/g, '')
    .match(/[\w\\]*(?:Hurricane|305 ?mm|MD_305_|Apollo|Artemis|Aryx_Railgun_windup_effect)[\w.]*/gi) || [];
  check('no CoreParts member keeps the Avenger\'s old GVK_AvengerGatlingTurret name (the legacy block id aside)',
    !/GVK_AvengerGatlingTurret(?!")\w*/.test(Object.values(src.cs).join('\n').replace(/\/\/[^\n]*/g, '')));
  check('Kharak\'s blocks, magazines, blueprints and CoreParts (comments aside) name the old ones only in the kept server ids', !left.length, left);
}

console.log(`\n${passed} checks passed${failed ? `, ${failed} failed` : ''}`);
process.exit(failed ? 1 : 0);
