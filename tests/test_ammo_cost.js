// Ammo cost method (docs/design/ammo-cost-method.md): the Studio's Ammo Maths reproduces every tracked ship magazine's
// in-mod blueprint (ingots, RUs, assembly time) from its damage, or the magazine is listed below with the reason it differs.
// A listed magazine that starts matching, or an unlisted one that stops, fails the test so the list stays true.
// Run: node tests/test_ammo_cost.js
'use strict';

const { loadStudio, makeChecker } = require('./studio_harness.js');
const { check, done } = makeChecker();

// Magazines whose live blueprint is not what the method gives today (the doc's cost-difference table)
const KNOWN_DIFFERENCES = {
  NATO_5p56x45mm: 'Ballistics_Interior BaseDamage 50 -> 25 (2023-05); the blueprint and the workbook still use 50',
  MediumCalibreAmmo: 'the workbook counted the Proximity shell\'s own 1,000, which deals nothing to grids; the method counts only its fragments',
  LargeRailgunAmmo: 'the blueprint was exported at Price Tier 1.1; the 2026-09 workbook and the Studio use 1.0',
  Missiles_Siege: 'Longsword fragments 8 -> 10 (2025-01-03); the blueprint and the workbook still use 8',
};

const studio = loadStudio();
const rows = studio.run(`
  amTrackedMags().filter((m) => (m.prerequisites || []).length).map((m) => {
    const r = amCompute(m, { weapons: false });
    const sbc = {}, method = {};
    for (const p of m.prerequisites) sbc[p.subtypeId] = p.amount;
    for (const p of r.prereqs) method[p.subtypeId] = p.amount;
    return { sub: m.subtypeId, magDmg: r.magDmg, price: r.serverPrice, sbc, method, craft: r.craft, sbcCraft: m.productionTime };
  })
`);

// Recipe amounts round to 0.1, so equal within rounding means every ingot within 0.05
const sameRecipe = (a, b) => {
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  return [...keys].every((k) => Math.abs((a[k] || 0) - (b[k] || 0)) <= 0.05 + 1e-9);
};

check('Every tracked ship magazine with a blueprint is checked (15)', rows.length === 15, rows.map((r) => r.sub));
for (const r of rows) {
  const matches = sameRecipe(r.sbc, r.method) && r.craft === r.sbcCraft;
  const known = KNOWN_DIFFERENCES[r.sub];
  if (known) check(`${r.sub} differs as listed (${known})`, !matches, { sbc: r.sbc, method: r.method });
  else check(`${r.sub}: method reproduces the in-mod recipe and ${r.sbcCraft} s (${r.price} SC)`, matches,
    { sbc: r.sbc, method: r.method, craft: r.craft, sbcCraft: r.sbcCraft });
}
for (const sub of Object.keys(KNOWN_DIFFERENCES)) {
  check(`Listed difference ${sub} is still a tracked magazine`, rows.some((r) => r.sub === sub));
}

// Hit chances (the workbook's ChanceToHit): priced damage per magazine
const dmg = Object.fromEntries(rows.map((r) => [r.sub, r.magDmg]));
check('Hydra HE priced at 0.75 x 15,001 = 11,250.75 (7,000 SC)', Math.abs(dmg.Missile200mm - 11250.75) < 1e-6);
check('Griffin HE priced at 0.75 x 12,001 = 9,000.75 (5,600 SC)', Math.abs(dmg.Missiles_Missile - 9000.75) < 1e-6);
check('Falcon priced at 20,001 own + 0.5 x 650,000 fragments = 345,001 (260,000 SC)', Math.abs(dmg.Others_Drone_Falcon - 345001) < 1e-6);
check('Flak PROX priced at 0.25 x 12,000 fragments = 3,000', Math.abs(dmg.MediumCalibreAmmo - 3000) < 1e-6);

done('Ammo cost');
