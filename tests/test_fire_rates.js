// Every RateOfFire is one WeaponCore can fire (hub GVK-Settings#909). WeaponCore waits a whole number of ticks between
// shots, (uint)(3600 / RateOfFire), so a rate such as 1500 fires 1800 and the terminal shows the wrong rate and DPS.
// Reads each weapon's resolved rate through the Studio's source pipeline (helpers, getters, omitted fields), plus every
// LoadingDef helper, which covers the members Kharak Arsenal's export swaps in. A Kharak Arsenal checkout is checked too
// when KHARAK_ARSENAL_DIR names one; Kharak-Arsenal has its own check (tests/check_fire_rates.js).
// Run: node tests/test_fire_rates.js
'use strict';
const fs = require('fs');
const path = require('path');
const W = require('../studio/wc_math.js');
const SP = require('../studio/source_pipeline.js');

let passed = 0, failed = 0;
function check(label, ok, detail) {
  if (ok) { passed++; console.log('  PASS  ' + label); }
  else { failed++; console.log('  FAIL  ' + label + (detail === undefined ? '' : ': ' + detail)); }
}

const c = (r) => W.rateOfFireCheck(r);
check('1500 fires 1800 (2 ticks); nearest feasible 1200 and 1800',
  !c(1500).feasible && c(1500).ticks === 2 && c(1500).fires === 1800 && c(1500).below === 1200 && c(1500).above === 1800);
check('480 fires 514.3 (7 ticks): write 514, never 515 (6 ticks, fires 600)',
  c(514).feasible && !c(515).feasible && c(515).above === 600 && c(515).below === 514 && c(480).above === 514 && c(480).below === 450);
check('320 -> 327, not 328 (10 ticks, fires 360)', c(327).feasible && !c(328).feasible && c(328).above === 360 && c(320).above === 327);
check('3600 is feasible; over 3600 fires 3600 at most; below 1 is not a rate',
  c(3600).feasible && c(1).feasible && !c(4000).feasible && c(4000).below === 3600 && !c(0).feasible);

// Against the tick replica (wc_math.js simulateFire): same ticks per shot, and a feasible rate fires exactly 3600 / ticks
// rounded down to it, an infeasible one faster
const disagree = [];
for (let r = 1; r <= 3600; r++) {
  const tps = W.simulateFire({ rof: r, magSize: 1, maxTicks: 1 }).ticksPerShot;
  const k = c(r);
  if (tps !== k.ticks || (k.feasible ? 3600 / tps - r >= 1 || 3600 / tps < r : 3600 / tps < r + 1)) disagree.push(r);
}
check('rateOfFireCheck matches the tick replica for every rate from 1 to 3600', disagree.length === 0, disagree.slice(0, 10).join(', '));

/// Problems with the fire rates in a set of CoreParts files ({ name: text }): every weapon's resolved RateOfFire and
/// every LoadingDef helper. Parse errors count, since an expression the pipeline can't read can't be checked either.
function rateProblems(cs) {
  const p = SP.parseAll(cs);
  const ref = (v) => (typeof v === 'string' ? (p.defs[v] || {}).value : v && v.__id ? (p.defs[v.__id] || {}).value : v);
  const problems = p.errors.map((e) => 'unreadable: ' + e);
  const judge = (where, loading) => {
    const rate = loading && loading.RateOfFire;
    if (typeof rate !== 'number') { problems.push(`${where}: no RateOfFire (WeaponCore reads 0 and fires once a minute)`); return; }
    const k = c(rate);
    if (k.feasible) return;
    const fires = k.ticks > 0 ? `${+k.fires.toFixed(1)} a minute (a shot every ${k.ticks > 1 ? k.ticks + ' ticks' : 'tick'})` : `${k.fires} a minute at most`;
    const fix = k.above === null ? `write ${k.below}` : k.below === null ? `write ${k.above}` : `write ${k.above}, or ${k.below} to fire slower`;
    problems.push(`${where}: RateOfFire ${rate} fires ${fires}; ${fix}`);
  };
  let count = 0;
  for (const w of p.weapons) {
    const hp = ref(w.def.HardPoint) || {};
    judge(`${w.defName} ("${w.name}")`, ref(hp.Loading) || ref(w.def.Loading));
    count++;
  }
  for (const [name, d] of Object.entries(p.defs)) {
    if (d.type === 'LoadingDef') { judge(`${name} (${d.file})`, d.value); count++; }
  }
  return { problems, count, defs: p.defs };
}

// The check fails on each way a bad rate can be written
const fixture = (body) => ({ 'F.cs': 'namespace Scripts { partial class Parts { ' + body + ' } }' });
const gun = (loading) => `WeaponDefinition A => new WeaponDefinition { Assignments = new ModelAssignmentsDef { MountPoints = new[] {
  new MountPointDef { SubtypeId = "A" } } }, HardPoint = new HardPointDef { PartName = "Gun A", Loading = ${loading} } };`;
const fails = (body) => rateProblems(fixture(body)).problems.length > 0;
check('fixtures: a feasible inline rate and helper pass',
  !fails(gun('new LoadingDef { RateOfFire = 1800 }')) && !fails('private LoadingDef L = new LoadingDef { RateOfFire = 514, };'));
check('fixtures: fail on no trailing comma, a value on the next line, an expression, an omitted rate, a getter override, over 3600',
  fails(gun('new LoadingDef { RateOfFire = 1500 }'))
  && fails('private LoadingDef L = new LoadingDef {\n RateOfFire =\n 1000\n , ReloadTime = 4 };')
  && fails('private LoadingDef L = new LoadingDef { RateOfFire = 60 * 8, };')
  && fails(gun('new LoadingDef { ReloadTime = 4 }'))
  && fails(gun('new LoadingDef { RateOfFire = 1800 }') + ' WeaponDefinition B { get { var weapon = A; weapon.HardPoint.Loading.RateOfFire = 515; return weapon; } }')
  && fails(gun('new LoadingDef { RateOfFire = 4000 }')));

/// CoreParts/**/*.cs, but not script/ (WeaponCore's own Structure.cs)
function readCoreParts(dir) {
  const out = {};
  const walk = (d) => {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      const f = path.join(d, e.name);
      if (e.isDirectory()) { if (e.name !== 'script') walk(f); }
      else if (e.name.endsWith('.cs')) out[path.relative(dir, f)] = fs.readFileSync(f, 'utf8');
    }
  };
  walk(dir);
  return out;
}

function report(label, dir) {
  const r = rateProblems(readCoreParts(dir));
  check(`${label}: all ${r.count} weapon and LoadingDef rates are rates WeaponCore can fire`, r.count > 0 && r.problems.length === 0,
    r.count ? '\n        ' + r.problems.join('\n        ') : 'no weapons found');
  return r;
}

const root = path.join(__dirname, '..');
const own = report('GVK_Weapons CoreParts', path.join(root, 'CoreParts'));
// The Gatlings fire at 1800, but their barrels keep the 1500 spin (and spin-up) they had: BarrelSpinRate 0 would follow the rate
const spins = ['Ballistics_Gatlings_Hardpoint_Loading', 'Ballistics_Gatlings_Sentinel_Loading', 'Ballistics_Gatlings_Sentinel_Loading_Public']
  .map((n) => [n, own.defs[n] && own.defs[n].value.BarrelSpinRate]);
check('Gatling and Sentinel loadings keep BarrelSpinRate 1500', spins.every(([, s]) => s === 1500), JSON.stringify(spins));

const arsenal = process.env.KHARAK_ARSENAL_DIR;
if (arsenal) report('Kharak Arsenal CoreParts (' + arsenal + ')', path.join(arsenal, 'CoreParts'));

// The Workbench warns as soon as an infeasible rate is typed, names the rates to write, and refuses 0 and over 3600
const { loadStudio } = require('./studio_harness.js');
const lint = loadStudio().run(`(() => {
  selectWeapon(weaponsDb.find((w) => w.subtypeId === 'LargeGatlingTurret').id);
  const rof = document.getElementById('wRateOfFire');
  const text = (v) => { rof.value = v; runWeaponCoreLinter(); return document.getElementById('linterText').textContent; };
  return { r1500: text('1500'), r1800: text('1800'), r514: text('514'), r515: text('515'), r4000: text('4000'), r0: text('0') };
})()`);
check('Workbench: 1500 warns it fires 1,800 and offers 1800 or 1200; 515 offers 600 or 514; 1800 and 514 do not warn',
  /RateOfFire 1500 really fires 1,800 a minute \(a shot every 2 ticks\).*Write 1800, or 1200 to fire slower/.test(lint.r1500)
    && /RateOfFire 515 really fires 600 a minute.*Write 600, or 514 to fire slower/.test(lint.r515)
    && !/really fires/.test(lint.r1800) && !/really fires/.test(lint.r514), JSON.stringify(lint));
check('Workbench: 0 and 4000 are errors (over 3600 WeaponCore waits 0 ticks and divides by it)',
  /^Error/.test(lint.r0) && /RateOfFire must be > 0/.test(lint.r0) && /^Error/.test(lint.r4000) && /RateOfFire 4000 is over 3600/.test(lint.r4000),
  JSON.stringify([lint.r0, lint.r4000]));

console.log(`\nFire rates: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
