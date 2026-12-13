// CI validation gate — fails the deploy if the parsed Studio data has any unresolved reference.
// Reuses the SAME parser the browser runs (studio/source_pipeline.js), so CI and the page can't disagree.
// Run: node tools/validate_studio_data.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import SP from '../studio/source_pipeline.js';
import MS from './mod_sources.js';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
// GVK_Weapons, Kharak Arsenal and Kharak's ModAdjuster patch on it (tools/mod_sources.js)
const { cs: csSources, sbc, extraMods } = MS.load();
const curationSrc = fs.readFileSync(path.join(root, 'studio', 'data', 'curation.js'), 'utf8');
const curation = JSON.parse(curationSrc.slice(curationSrc.indexOf('=') + 1).trim().replace(/;\s*$/, ''));

const built = SP.buildStudioData(csSources, sbc, curation, extraMods);

let fail = 0;
const die = (msg) => { console.error('GATE FAIL: ' + msg); fail++; };
const info = (msg) => console.log('gate: ' + msg);

info(`parsed ${Object.keys(csSources).length} C# files, ${built.weapons.length} weapon entries, `
  + `${Object.keys(built.ammos).length} ammos, ${built.magazines.length} magazines`);

// PASS lines use the same format as the scratch/ suites so run_studio_tests.js can count them
const gate = (label, problem) => { if (problem) die(problem); else console.log('  PASS  ' + label); };

// Hard gate: any parse error (includes the unresolved-magazine scan) or unresolved weapon->ammo ref.
gate('zero parse errors (incl. unresolved-magazine scan)', built.errors.length && built.errors.join('\nGATE FAIL: '));
gate('zero unresolved weapon -> ammo references', built.warnings.length && built.warnings.join('\nGATE FAIL: '));

// Spot checks on the pair that started all this — cheap insurance against parser regressions.
const hurricane = built.weapons.find((w) => w.subtypeId === 'ARYXHurricaneCannon');
const odin = built.weapons.find((w) => w.subtypeId === 'odin');
gate('Hurricane resolves to the 480mm round', !hurricane ? 'Hurricane entry missing'
  : hurricane.ammoName !== 'Ballistics_HeavyCannon' && `Hurricane ammo = ${hurricane.ammoName}`);
gate('Odin resolves to its clone round (MaxTrajectory 4300)', !odin ? 'Odin entry missing'
  : odin.ammoName !== 'Ballistics_HeavyCannon_Odin' ? `Odin ammo = ${odin.ammoName}`
  : odin.maxTrajectory !== 4300 && `Odin maxTrajectory = ${odin.maxTrajectory}`);

if (fail) {
  console.error(`\nGate rejected the deploy: ${fail} problem(s). Fix the definitions, not this script.`);
  process.exit(1);
}
console.log('\nGate PASS — data resolves clean. Deploying.');
