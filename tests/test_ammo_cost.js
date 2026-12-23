// Ammo cost method (docs/design/ammo-cost-method.md): the Studio's Ammo Maths reproduces every tracked ship magazine's
// in-mod blueprint (ingots, RUs, assembly time) from its damage, or the magazine is listed below with the reason it differs.
// A listed magazine that starts matching, or an unlisted one that stops, fails the test so the list stays true.
// Run: node tests/test_ammo_cost.js
'use strict';

const { loadStudio, makeChecker } = require('./studio_harness.js');
const { check, done } = makeChecker();

// Magazines whose live blueprint is not what the method gives today (the doc's cost-difference table)
const KNOWN_DIFFERENCES = {};
// Magazines another open PR reprices: not checked either way until it merges, then removed from here
const PENDING = {};

const studio = loadStudio();
const rows = studio.run(`
  amTrackedMags().filter((m) => (m.prerequisites || []).length).map((m) => {
    const r = amCompute(m, { weapons: false });
    const sbc = {}, method = {};
    for (const p of m.prerequisites) sbc[p.subtypeId] = p.amount;
    for (const p of r.prereqs) method[p.subtypeId] = p.amount;
    return { sub: m.subtypeId, magDmg: r.magDmg, price: r.serverPrice, sbc, method, craft: r.craft, sbcCraft: m.productionTime,
      vol: r.vol, mass: r.mass, sbcVol: m.volume, sbcMass: m.mass };
  })
`);

// Recipe amounts round to 0.1, so equal within rounding means every ingot within 0.05
const sameRecipe = (a, b) => {
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  return [...keys].every((k) => Math.abs((a[k] || 0) - (b[k] || 0)) <= 0.05 + 1e-9);
};

check('Every tracked ship magazine with a blueprint is checked (16)', rows.length === 16, rows.map((r) => r.sub));
for (const r of rows) {
  const matches = sameRecipe(r.sbc, r.method) && r.craft === r.sbcCraft;
  const known = KNOWN_DIFFERENCES[r.sub];
  if (PENDING[r.sub]) console.log(`  SKIP  ${r.sub}: ${PENDING[r.sub]}`);
  else if (known) check(`${r.sub} differs as listed (${known})`, !matches, { sbc: r.sbc, method: r.method });
  else check(`${r.sub}: method reproduces the in-mod recipe and ${r.sbcCraft} s (${r.price} SC)`, matches,
    { sbc: r.sbc, method: r.method, craft: r.craft, sbcCraft: r.sbcCraft });
}
for (const sub of [...Object.keys(KNOWN_DIFFERENCES), ...Object.keys(PENDING)]) {
  check(`Listed difference ${sub} is still a tracked magazine`, rows.some((r) => r.sub === sub));
}

// Hit chances (the workbook's ChanceToHit): priced damage per magazine
const dmg = Object.fromEntries(rows.map((r) => [r.sub, r.magDmg]));
check('Hydra HE priced at 0.75 x 15,001 = 11,250.75 (7,000 SC)', Math.abs(dmg.Missile200mm - 11250.75) < 1e-6);
check('Griffin HE priced at 0.75 x 12,001 = 9,000.75 (5,600 SC)', Math.abs(dmg.Missiles_Missile - 9000.75) < 1e-6);
check('Falcon priced at 20,001 own + 0.5 x 650,000 fragments = 345,001 (260,000 SC)', Math.abs(dmg.Others_Drone_Falcon - 345001) < 1e-6);
check('Flak shell priced on its Impact mode (Ballistics_Flak_HE), not Proximity', studio.run(`amLeversFor(amMag('MediumCalibreAmmo')).ammoKey`) === 'Ballistics_Flak_HE');
const flak = rows.find((r) => r.sub === 'MediumCalibreAmmo') || {};
check('Flak shell under clip C3: 1,500 SC, 34 L, 210 kg, 14 s, as the live magazine and blueprint',
  [flak.price, flak.vol, flak.mass, flak.craft].join() === '1500,34,210,14' && flak.sbcVol === 34 && flak.sbcMass === 210,
  { price: flak.price, vol: flak.vol, mass: flak.mass, craft: flak.craft, sbcVol: flak.sbcVol, sbcMass: flak.sbcMass });
// Hub GVK-Settings#905: Keen's 200-round box, at the 5.56 magazine's cost per round
const box = rows.find((r) => r.sub === 'AntiPersonnelTurret_Mag') || {};
check('Interior box: 200 rounds, 5,000 damage, 2,500 SC, 62 L, 130 kg, 23 s, as the live box and blueprint',
  [box.magDmg, box.price, box.vol, box.mass, box.craft].join() === '5000,2500,62,130,23' && box.sbcVol === 62 && box.sbcMass === 130,
  { damage: box.magDmg, price: box.price, vol: box.vol, mass: box.mass, craft: box.craft, sbcVol: box.sbcVol, sbcMass: box.sbcMass });

done('Ammo cost');
