// Runs every Weapon Studio test suite plus the CI data gate and prints one summary.
// Run: node tests/run_studio_tests.js
'use strict';
const { spawnSync } = require('child_process');
const path = require('path');

const root = path.join(__dirname, '..');
// [label, script, optional args]
const suites = [
  ['Source pipeline', 'tests/test_source_pipeline.js'],
  ['Snapshot fresh', 'tools/export_snapshots.js', ['--check']],
  ['Curation', 'tests/test_curation.js'],
  ['ShipCore fresh', 'tools/export_shipcore_groups.js', ['--check']],
  ['ShipCore UPs / Relic', 'tests/test_shipcore_groups.js'],
  ['Weld times', 'tests/test_build_time.js'],
  ['WeaponCore parity', 'tests/test_wc_parity.js'],
  ['Cadence', 'tests/test_cadence.js'],
  ['Fire rates', 'tests/test_fire_rates.js'],
  ['Damage', 'tests/test_damage.js'],
  ['Studio smoke', 'tests/test_studio_smoke.js'],
  ['Ammo cost', 'tests/test_ammo_cost.js'],
  ['Screen', 'tests/test_screen.js'],
  ['EWAR / PD', 'tests/test_ewar_pd.js'],
  ['Max Range card', 'tests/test_max_range_card.js'],
  ['Detonations', 'tests/test_detonations.js'],
  ['WC defaults', 'tests/test_wc_defaults.js'],
  ['Flight profile', 'tests/test_flight_profile.js'],
  ['Catalog', 'tests/test_catalog.js'],
  ['Glossary wording', 'tests/test_glossary.js'],
  ['Kharak Arsenal source', 'tests/test_arsenal_source.js'],
  ['CI data gate', 'tools/validate_studio_data.mjs'],
];

let failed = 0;
for (const [label, file, args] of suites) {
  const r = spawnSync(process.execPath, [file, ...(args || [])], { cwd: root, encoding: 'utf8' });
  const out = (r.stdout || '') + (r.stderr || '');
  const passes = (out.match(/^\s*PASS\b/gm) || []).length;
  const fails = out.match(/^\s*FAIL\b.*$/gm) || [];
  const ok = r.status === 0;
  if (!ok) failed++;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${label.padEnd(18)} ${passes} checks passed${fails.length ? `, ${fails.length} failed` : ''}`);
  if (!ok) {
    for (const f of fails) console.log('        ' + f.trim());
    if (!fails.length) console.log(out.split(/\r?\n/).slice(-15).map((l) => '        ' + l).join('\n'));
  }
}
console.log(failed ? `\n${failed} suite(s) failed` : '\nAll suites passed');
process.exit(failed ? 1 : 0);
