// Every written RateOfFire is one WeaponCore can fire (hub GVK-Settings#909). WeaponCore waits a whole number of ticks
// between shots, (uint)(3600 / RateOfFire), so a rate such as 1500 fires 1800 and the terminal shows the wrong rate and DPS.
// Covers GVK_Weapons' CoreParts, which holds every value Kharak Arsenal's export copies (its public-changes Members swaps
// in members that live here too), and a Kharak Arsenal checkout when one is found (KHARAK_ARSENAL_DIR, or ../Kharak-Arsenal).
// Run: node tests/test_fire_rates.js
'use strict';
const fs = require('fs');
const path = require('path');
const W = require('../studio/wc_math.js');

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

// The rule agrees with the Studio's tick replica of WeaponCore (wc_math.js simulateFire) for every rate from 1 to 3600
const disagree = [];
for (let r = 1; r <= 3600; r++) {
  const tps = W.simulateFire({ rof: r, magSize: 1, maxTicks: 1 }).ticksPerShot;
  const k = c(r);
  if (tps !== k.ticks || k.feasible !== (Math.floor(3600 / tps) === r)) disagree.push(r);
}
check('rateOfFireCheck matches the tick replica\'s ticks per shot for rates 1 to 3600', disagree.length === 0, disagree.slice(0, 10).join(', '));

// The Workbench warns as soon as an infeasible rate is typed, and names the rates to write instead
const { loadStudio } = require('./studio_harness.js');
const lint = loadStudio().run(`(() => {
  selectWeapon(weaponsDb.find((w) => w.subtypeId === 'LargeGatlingTurret').id);
  const rof = document.getElementById('wRateOfFire');
  const text = (v) => { rof.value = v; runWeaponCoreLinter(); return document.getElementById('linterText').textContent; };
  return { bad: text('1500'), good: text('1800') };
})()`);
check('Workbench: RateOfFire 1500 warns it fires 1,800 and offers 1800 or 1200; 1800 does not warn',
  /RateOfFire 1500 really fires 1,800 a minute \(a shot every 2 ticks\).*Write 1800, or 1200 to fire slower/.test(lint.bad)
    && !/RateOfFire \d+ really fires/.test(lint.good), JSON.stringify(lint));

/// Every numeric RateOfFire in a CoreParts folder, named by its LoadingDef member or its weapon (PartName).
function scanRates(dir) {
  const out = [];
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.cs')).sort()) {
    const lines = fs.readFileSync(path.join(dir, f), 'utf8').replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, ' ')).split(/\r?\n/);
    let def = '', defLine = -1, member = '', memberLine = -1, part = '', partLine = -1;
    lines.forEach((raw, i) => {
      const line = raw.replace(/\/\/.*$/, '');
      let m;
      if ((m = line.match(/\bWeaponDefinition\s+(\w+)/))) { def = m[1]; defLine = i; }
      if ((m = line.match(/\bLoadingDef\s+(\w+)\s*(=|=>)/))) { member = m[1]; memberLine = i; }
      if ((m = line.match(/\bPartName\s*=\s*"([^"]*)"/))) { part = m[1]; partLine = i; }
      for (const r of line.matchAll(/\bRateOfFire\s*=\s*(-?\d+)\s*[,;]/g)) {
        const name = memberLine > defLine ? member : (partLine > defLine ? `${def} ("${part}")` : def);
        out.push({ where: `${f}:${i + 1}`, name, rate: Number(r[1]) });
      }
    });
  }
  return out;
}

function report(label, dir) {
  const rates = scanRates(dir);
  const bad = rates.filter((x) => !c(x.rate).feasible).map((x) => {
    const k = c(x.rate);
    return `${x.where} ${x.name}: RateOfFire ${x.rate} fires ${+k.fires.toFixed(1)} a minute (a shot every ${k.ticks} ticks); `
      + `write ${k.above === null ? k.below : k.above}${k.below !== null && k.above !== null ? `, or ${k.below} to fire slower` : ''}`;
  });
  check(`${label}: all ${rates.length} RateOfFire values are rates WeaponCore can fire`, rates.length > 0 && bad.length === 0,
    rates.length ? '\n        ' + bad.join('\n        ') : 'no RateOfFire found');
}

const root = path.join(__dirname, '..');
report('GVK_Weapons CoreParts', path.join(root, 'CoreParts'));
const arsenal = [process.env.KHARAK_ARSENAL_DIR, path.join(root, '..', 'Kharak-Arsenal')]
  .find((d) => d && fs.existsSync(path.join(d, 'CoreParts')));
if (arsenal) report('Kharak Arsenal CoreParts (' + arsenal + ')', path.join(arsenal, 'CoreParts'));
else console.log('  SKIP  no Kharak Arsenal checkout next to this repo; its export copies the values checked above');

console.log(`\nFire rates: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
