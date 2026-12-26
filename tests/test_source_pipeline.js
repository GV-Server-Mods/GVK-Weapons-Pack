// Test harness for studio/source_pipeline.js (M1). Run: node tests/test_source_pipeline.js
const fs = require('fs'), path = require('path');
const SP = require('../studio/source_pipeline.js');

const dir = path.join(__dirname, '..', 'CoreParts');
const sources = {};
for (const f of fs.readdirSync(dir)) {
  if (f.endsWith('.cs') && !/Animations/.test(f)) sources[f] = fs.readFileSync(path.join(dir, f), 'utf8');
}

const r = SP.parseAll(sources);
const defCount = Object.keys(r.defs).length;
console.log('files parsed:', Object.keys(sources).length,
  '| defs:', defCount,
  '| ammoDefs:', Object.keys(r.ammos).length,
  '| weaponDefs:', r.weapons.length);

const { check, done } = require('./studio_harness.js').makeChecker();

const base = r.ammos['Ballistics_HeavyCannon'] && r.ammos['Ballistics_HeavyCannon'].def;
const odin = r.ammos['Ballistics_HeavyCannon_Odin'] && r.ammos['Ballistics_HeavyCannon_Odin'].def;
check('Odin clone ammo exists', !!odin);
check('base 480mm ammo exists', !!base);
if (odin) {
  check('Odin magazine inherits base 480mm', odin.AmmoMagazine === 'Ballistics_HeavyCannon', odin.AmmoMagazine);
  check('Odin round name', odin.AmmoRound === 'Ballistics_HeavyCannon_Odin', odin.AmmoRound);
  check('Odin mass 2000', odin.Mass === 2000, odin.Mass);
  check('Odin backKickForce 1500000', odin.BackKickForce === 1500000, odin.BackKickForce);
  check('Odin maxTrajectory 4300', odin.Trajectory && odin.Trajectory.MaxTrajectory === 4300,
    odin.Trajectory && odin.Trajectory.MaxTrajectory);
  console.log('   info: Odin NpcSafe =', odin.NpcSafe, '| Base NpcSafe =', base && base.NpcSafe);
}
if (base && base.Trajectory) {
  check('base 480mm untouched by clone eval (MaxTrajectory 3300)', base.Trajectory.MaxTrajectory === 3300,
    base.Trajectory.MaxTrajectory);
  check('base magazine intact', base.AmmoMagazine === 'Ballistics_HeavyCannon', base.AmmoMagazine);
}

// In-flight models: a ModelName with a leading backslash loads from the mod (WeaponCore AmmoConstants.cs:1253),
// so the file must exist under Content, or WeaponCore draws nothing.
for (const [name, a] of Object.entries(r.ammos)) {
  const m = a.def && a.def.AmmoGraphics && a.def.AmmoGraphics.ModelName;
  if (typeof m === 'string' && m.startsWith('\\')) {
    const f = path.join(__dirname, '..', 'Content', ...m.slice(1).split('\\'));
    check(`${name} ModelName resolves in Content`, fs.existsSync(f), m);
  }
}
// Every SBC Model, build stage File and Icon path must exist in Content or the game's Content (hub GVK-Settings#876:
// renamed model and icon files). The game folder is SE_GAME_ROOT, else Steam's default; without it only mod paths count.
{
  const content = path.join(__dirname, '..', 'Content');
  const gameRoot = process.env.SE_GAME_ROOT || 'C:\\Program Files (x86)\\Steam\\steamapps\\common\\SpaceEngineers';
  const game = fs.existsSync(path.join(gameRoot, 'Content')) ? path.join(gameRoot, 'Content') : null;
  const missing = [];
  let seen = 0;
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).forEach((e) => {
    const f = path.join(d, e.name);
    if (e.isDirectory()) return walk(f);
    if (!e.name.endsWith('.sbc')) return;
    const text = fs.readFileSync(f, 'utf8').replace(/<!--[\s\S]*?-->/g, '');
    for (const m of text.matchAll(/<(?:Model|Icon)>([^<]+\.(?:mwm|dds|png))<\/(?:Model|Icon)>|\bFile="([^"]+\.mwm)"/g)) {
      const rel = (m[1] || m[2]).trim().replace(/^[\\/]+/, '').split(/[\\/]/);
      seen++;
      if (fs.existsSync(path.join(content, ...rel))) continue;
      if (game ? !fs.existsSync(path.join(game, ...rel)) : rel[0] === 'Models' && /^GVK_/.test(rel[1] || '')) {
        missing.push(`${path.basename(f)}: ${rel.join('\\')}`);
      }
    }
  });
  walk(path.join(content, 'Data'));
  check(`every SBC Model, build stage and Icon path resolves (${seen} paths${game ? '' : ', game folder not found'})`,
    seen > 0 && !missing.length, [...new Set(missing)].slice(0, 20));
}
const projModel = '\\Models\\GVK_Ammo\\GVK_480mmProjectile.mwm';
check('Thor and Odin rounds fly the GVK 480mm projectile model',
  base && odin && base.AmmoGraphics.ModelName === projModel && odin.AmmoGraphics.ModelName === projModel,
  base && base.AmmoGraphics.ModelName);

const thor = r.weapons.find((w) => w.subtypeIds.includes('KharakArsenal_ThorTurret'));
const odinW = r.weapons.find((w) => w.subtypeIds.includes('odin'));
check('Thor weapon def found', !!thor);
check('Odin weapon def found', !!odinW);
if (thor) {
  check('Thor assignedAmmos = [Ballistics_HeavyCannon]',
    JSON.stringify(thor.assignedAmmos) === '["Ballistics_HeavyCannon"]',
    JSON.stringify(thor.assignedAmmos));
  check('Thor NPC subtype present', thor.subtypeIds.includes('KharakArsenal_ThorTurret_NPC'));
  check('Thor PartName', /thor/i.test(thor.name), thor.name);
}
if (odinW) {
  check('Odin assignedAmmos = [Ballistics_HeavyCannon_Odin]',
    JSON.stringify(odinW.assignedAmmos) === '["Ballistics_HeavyCannon_Odin"]',
    JSON.stringify(odinW.assignedAmmos));
  check('Odin NPC subtype present', odinW.subtypeIds.includes('odin_NPC'));
}

check('zero unresolved weapon→ammo refs', r.warnings.length === 0, r.warnings.join('; '));
check('zero parse errors', r.errors.length === 0, r.errors.slice(0, 6).join(' | '));

console.log('\n--- all weapon defs (defName | subtypes | ammos | RoF | reload) ---');
for (const w of r.weapons) {
  console.log(w.defName, '|', w.subtypeIds.join(','), '=>', JSON.stringify(w.assignedAmmos),
    '|', w.rateOfFire, '|', w.reloadTime);
}
// ---------------- M2: full studio data build from C# + SBC + Curation ----------------
const dataDir = path.join(__dirname, '..', 'studio', 'data');
function loadBundledJs(file) {
  let s = fs.readFileSync(path.join(dataDir, file), 'utf8');
  s = s.replace(/^\/\/.*$/gm, '');
  s = s.slice(s.indexOf('=') + 1);
  const end = Math.max(s.lastIndexOf('}'), s.lastIndexOf(']')); // trailing window-guard lines exist in some files
  return JSON.parse(s.slice(0, end + 1));
}
const curationSrc = fs.readFileSync(path.join(dataDir, 'curation.js'), 'utf8');
const curation = JSON.parse(curationSrc.slice(curationSrc.indexOf('=') + 1).trim().replace(/;\s*$/, ''));
const sbcDir = path.join(__dirname, '..', 'Content', 'Data');
const cubeBlocks = {};
for (const f of fs.readdirSync(path.join(sbcDir, 'CubeBlocks'))) {
  if (f.endsWith('.sbc')) cubeBlocks[f] = fs.readFileSync(path.join(sbcDir, 'CubeBlocks', f), 'utf8');
}
const built = SP.buildStudioData(sources, {
  magazines: [
    fs.readFileSync(path.join(sbcDir, 'AmmoMagazines_Ship.sbc'), 'utf8'),
    fs.readFileSync(path.join(sbcDir, 'AmmoMagazines_Handheld.sbc'), 'utf8'),
  ],
  blueprints: fs.readFileSync(path.join(sbcDir, 'Blueprints.sbc'), 'utf8'),
  cubeBlocks,
}, curation);

console.log('\n--- M2: buildStudioData ---');
console.log('built: weapons', built.weapons.length, '| ammos', Object.keys(built.ammos).length,
  '| magazines', built.magazines.length, '| blocks', Object.keys(built.blocks).length);
check('M2 build: zero errors (incl. phantom-magazine scan)', built.errors.length === 0,
  built.errors.slice(0, 4).join(' | '));

const bThor = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_ThorTurret');
const bOdin = built.weapons.find((w) => w.subtypeId === 'odin');
const bOdinNpc = built.weapons.find((w) => w.subtypeId === 'odin_NPC');
check('built Thor keeps curated id', bThor && bThor.id === 'L__Heavy_Cannon_Thor_Turret', bThor && bThor.id);
check('built Thor displayName from SBC', bThor && bThor.displayName === '*H.Cannon* Thor Turret',
  bThor && bThor.displayName);
check('built Thor magazineSize 1 (480mm)', bThor && bThor.magazineSize === 1, bThor && bThor.magazineSize);
check('built Thor ammo = 480mm round', bThor && bThor.ammoName === 'Ballistics_HeavyCannon', bThor && bThor.ammoName);
check('built Thor components from SBC', bThor && bThor.components.length > 5, bThor && bThor.components.length);
check('built Odin exists', !!bOdin);
check('built Odin ammo = Odin round', bOdin && bOdin.ammoName === 'Ballistics_HeavyCannon_Odin', bOdin && bOdin.ammoName);
check('built Odin maxTrajectory 4300 (from clone)', bOdin && bOdin.maxTrajectory === 4300, bOdin && bOdin.maxTrajectory);
check('built Odin NPC entry exists', !!bOdinNpc, !!bOdinNpc);

// Fix assertions: HardPointUsable and helper inlining
const fragAmmo = built.ammos['NATO_25x184mm_Dual_Fragment'];
check('NATO_25x184mm_Dual_Fragment hardPointUsable is false', fragAmmo && fragAmmo.hardPointUsable === false, fragAmmo && fragAmmo.hardPointUsable);

const bAvenger = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_AvengerTurret');
check('Avenger resolves to NATO_25x184mm',
  bAvenger && JSON.stringify(bAvenger.assignedAmmos) === '["NATO_25x184mm"]',
  bAvenger && JSON.stringify(bAvenger.assignedAmmos));

const bKhopesh = built.weapons.find((w) => w.subtypeId === 'KhopeshTurret');
check('Khopesh inlined loading: rateOfFire === 360', bKhopesh && bKhopesh.rateOfFire === 360, bKhopesh && bKhopesh.rateOfFire);
check('Khopesh inlined loading: reloadTime === 90', bKhopesh && bKhopesh.reloadTime === 90, bKhopesh && bKhopesh.reloadTime);
check('Khopesh inlined hardware: rotateRate === 0.025', bKhopesh && bKhopesh.rotateRate === 0.025, bKhopesh && bKhopesh.rotateRate);

const bThrasher = built.weapons.find((w) => w.subtypeId === 'ARYXHeavyFlakTurret');
check('Thrasher rateOfFire === 480', bThrasher && bThrasher.rateOfFire === 480, bThrasher && bThrasher.rateOfFire);
const droneSpread = ['Others_Drone_Offense_Advanced', 'Others_Drone_Defense_Main'].map((k) => built.ammos[k].fragment.degrees);
// WeaponCore halves Fragment.Degrees but not DeviateShotAngle
const bSentinel = built.weapons.find((w) => w.subtypeId === 'KharakArsenal_SentinelTurret');
check('Marmot shots spread as wide as the Sentinel\'s', bSentinel && droneSpread.every((d) => d / 2 === bSentinel.deviateShotAngle), droneSpread);

// WeaponCore never re-mixes a travel sound in flight, so the drones' engine must fade out by itself
const audio = fs.readFileSync(path.join(__dirname, '..', 'Content', 'Data', 'Audio', 'Audio.sbc'), 'utf8');
for (const k of ['Others_Drone_Offense_Advanced', 'Others_Drone_Defense_Main']) {
  const cue = (audio.match(/<Sound>[\s\S]*?<\/Sound>/g) || []).find((s) => s.includes(`<SubtypeId>${built.ammos[k].audio.travelSound}</SubtypeId>`)) || '';
  const loop = (cue.match(/<Loop>(.*?)<\/Loop>/) || [])[1];
  check(`${k}: the engine fades out to 2 km on one loop`,
    /<MaxDistance>2000</.test(cue) && /<VolumeCurve>Poly2</.test(cue) && !cue.includes('DistantSound')
      && !!loop && fs.existsSync(path.join(__dirname, '..', 'Content', loop.replace(/\\/g, '/'))), cue);
}

// HardwareDef.CriticalReaction.Enable (WC warhead flag) -> weapon.criticalReaction
const detSubs = built.weapons.filter((w) => w.criticalReaction).map((w) => w.subtypeId).sort();
check('criticalReaction set on exactly the warheads and explosive barrels',
  JSON.stringify(detSubs) === '["LargeExplosiveBarrel","LargeWarhead","SmallExplosiveBarrel","SmallWarhead"]', JSON.stringify(detSubs));
check('criticalReaction is false (not missing) on every other weapon',
  built.weapons.every((w) => w.criticalReaction === true || w.criticalReaction === false));

// SmartsDef steering: needs Aggressiveness > 0 and MaxLateralThrust > 0
const steerBad = [];
for (const [name, entry] of Object.entries(r.ammos)) {
  const sm = ((entry.def.Trajectory || {}).Smarts) || {};
  const want = (parseFloat(sm.Aggressiveness) || 0) > 0 && (parseFloat(sm.MaxLateralThrust) || 0) > 0;
  if (SP.ammoShape(name, entry.def, '').trajectory.steers !== want) steerBad.push(name);
}
check('trajectory.steers follows Smarts Aggressiveness + MaxLateralThrust on every ammo', steerBad.length === 0, steerBad.join(', '));
check('Flak PROX does not steer; at least one Smart missile does',
  built.ammos.Ballistics_Flak.trajectory.steers === false && Object.values(built.ammos).some((a) => a.trajectory.guidance === 'Smart' && a.trajectory.steers));

// Magazine parity: the real 480mm magazine must resolve with blueprint data.
const bMag = built.magazines.find((m) => m.subtypeId === 'Ballistics_HeavyCannon');
check('built 480mm magazine exists', !!bMag);
if (bMag) {
  check('480mm magazine capacity 1', bMag.capacity === 1, bMag.capacity);
  check('480mm magazine has blueprint + prerequisites',
    !!bMag.blueprintSubtype && bMag.prerequisites.length > 0 && bMag.productionTime > 0,
    JSON.stringify([bMag.blueprintSubtype, bMag.prerequisites.length, bMag.productionTime]));
  check('480mm magazine localIcon from Curation', !!bMag.localIcon, bMag.localIcon);
}

// Ammo parity vs bundled for the plain def; for the Odin clone assert the CORRECTED values
// (bundled data was the corrupt version: phantom mag, mass 1, npcSafe false, range 1500).
const bundledAmmos = loadBundledJs('ammos_data.js');
// Neither is a live def in CoreParts (Missiles_Missile_NPC is commented out in Missiles_LightMissile_Ammo.cs;
// Missiles_Torpedo_NPC was removed with the Crusader) — the old bundled data wrongly catalogued them as live.
const deadInSource = ['Missiles_Missile_NPC', 'Missiles_Torpedo_NPC'];
function pick(a) {
  return a && JSON.stringify([a.ammoMagazine, a.baseDamage, a.mass, a.backKickForce, a.npcSafe,
    a.trajectory.maxTrajectory, a.trajectory.desiredSpeed, a.shape]);
}
check('ammo parity vs bundled: Ballistics_HeavyCannon',
  pick(built.ammos['Ballistics_HeavyCannon']) === pick(bundledAmmos['Ballistics_HeavyCannon']),
  '\n   built:   ' + pick(built.ammos['Ballistics_HeavyCannon']) + '\n   bundled: ' + pick(bundledAmmos['Ballistics_HeavyCannon']));
check('Odin clone data corrected (fixes the original Studio bug)',
  pick(built.ammos['Ballistics_HeavyCannon_Odin']) ===
    '["Ballistics_HeavyCannon",10000,2000,1500000,true,4300,600,"LineShape"]',
  pick(built.ammos['Ballistics_HeavyCannon_Odin']));
check('all bundled ammo keys present in built data (minus dead defs)',
  Object.keys(bundledAmmos).every((k) => built.ammos[k] || deadInSource.includes(k)),
  Object.keys(bundledAmmos).filter((k) => !built.ammos[k] && !deadInSource.includes(k)).join(', '));

// Informational: field-level parity across ALL ammos (count mismatches, don't fail).
let mismatches = 0;
const mismatchSamples = [];
for (const k of Object.keys(bundledAmmos)) {
  const b = built.ammos[k], o = bundledAmmos[k];
  if (!b) { mismatches++; mismatchSamples.push(k + ': missing in built'); continue; }
  for (const f of ['ammoMagazine', 'baseDamage', 'mass', 'backKickForce', 'shape']) {
    if (JSON.stringify(b[f]) !== JSON.stringify(o[f])) {
      mismatches++;
      if (mismatchSamples.length < 8) mismatchSamples.push(k + '.' + f + ': built=' + JSON.stringify(b[f]) + ' bundled=' + JSON.stringify(o[f]));
      break;
    }
  }
}

// --- validateLiveData (atomic-swap guard) tests ---
const checkV = check;
const V = SP.validateLiveData;
checkV('accepts complete data', V({weapons:[{assignedAmmos:['A'],ammoName:'A'}],ammos:{A:{}},magazines:[{subtypeId:'m'}],blocks:{b:{}}}) === null);
checkV('rejects null', V(null) === 'no data object');
checkV('rejects empty weapons', V({weapons:[],ammos:{A:{}},magazines:[{subtypeId:'m'}],blocks:{b:{}}}).indexOf('weapons') >= 0);
checkV('rejects empty ammos', V({weapons:[{assignedAmmos:['A']}],ammos:{},magazines:[{subtypeId:'m'}],blocks:{b:{}}}).indexOf('ammos') >= 0);
checkV('rejects empty magazines', V({weapons:[{assignedAmmos:['A']}],ammos:{A:{}},magazines:[],blocks:{b:{}}}).indexOf('magazines') >= 0);
checkV('rejects empty blocks', V({weapons:[{assignedAmmos:['A']}],ammos:{A:{}},magazines:[{subtypeId:'m'}],blocks:{}}).indexOf('blocks') >= 0);
checkV('rejects unresolved ammo ref', V({weapons:[{assignedAmmos:['Missing'],ammoName:'Missing'}],ammos:{A:{}},magazines:[{subtypeId:'m'}],blocks:{b:{}}}).indexOf('unresolved') >= 0);

done('Source pipeline');
