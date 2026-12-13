// The Mod Source the Studio data is built from: GVK_Weapons, plus the two other repos Kharak needs for its weapons
// (hub GVK-Settings#864):
// - Kharak Arsenal: the public weapons mod; its player blocks and CoreParts (the Sentinel) left GVK_Weapons.
// - GVK_Settings: Kharak's ModAdjuster patch on Kharak Arsenal's blocks (Prototech parts, weld time, Kharak names).
// Each is found at its environment variable (CI checks them out there), else beside this repo (the owner's
// MDK2 Mods folder), else in ~/source/repos/MDK2 Mods. A missing repo is an error: the Studio would lose weapons.
// Used by tools/export_snapshots.js, tools/validate_studio_data.mjs and the tests.
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const ARSENAL = { name: 'Kharak Arsenal', folder: 'Kharak-Arsenal', env: 'KHARAK_ARSENAL_DIR', marker: 'Kharak-Arsenal.csproj' };
const SETTINGS = { name: 'GVK_Settings', folder: 'GVK_Settings', env: 'GVK_SETTINGS_DIR', marker: 'GVK_Settings.csproj' };
// Kharak's ModAdjuster patches on Kharak Arsenal's blocks, in GVK_Settings
const PATCHES = ['Content/Data/ModAdjuster/CubeBlocks/CubeBlocks_KharakArsenal.xml'];

function findRepo(repo) {
  const tried = [process.env[repo.env], path.join(ROOT, '..', repo.folder), path.join(os.homedir(), 'source', 'repos', 'MDK2 Mods', repo.folder)]
    .filter(Boolean);
  const found = tried.find((p) => fs.existsSync(path.join(p, repo.marker)));
  if (!found) throw new Error(`${repo.name} not found (set ${repo.env}; tried ${tried.join(', ')})`);
  return path.resolve(found);
}

// CoreParts/*.cs of a mod, animation files left out (the parser skips them and they hold no Studio data)
function coreParts(root) {
  const cs = {};
  for (const f of fs.readdirSync(path.join(root, 'CoreParts'))) {
    if (f.endsWith('.cs') && !/Animation/.test(f)) cs[f] = fs.readFileSync(path.join(root, 'CoreParts', f), 'utf8');
  }
  return cs;
}

function cubeBlocks(root) {
  const dir = path.join(root, 'Content', 'Data', 'CubeBlocks');
  const out = {};
  for (const f of fs.existsSync(dir) ? fs.readdirSync(dir) : []) {
    if (f.endsWith('.sbc')) out[f] = fs.readFileSync(path.join(dir, f), 'utf8');
  }
  return out;
}

// Arguments for SourcePipeline.buildStudioData(cs, sbc, curation, extraMods)
function load() {
  const data = path.join(ROOT, 'Content', 'Data');
  const arsenal = findRepo(ARSENAL);
  const settings = findRepo(SETTINGS);
  return {
    cs: coreParts(ROOT),
    sbc: {
      magazines: ['AmmoMagazines_Ship.sbc', 'AmmoMagazines_Handheld.sbc'].map((f) => fs.readFileSync(path.join(data, f), 'utf8')),
      blueprints: fs.readFileSync(path.join(data, 'Blueprints.sbc'), 'utf8'),
      cubeBlocks: cubeBlocks(ROOT),
      modAdjuster: PATCHES.map((p) => fs.readFileSync(path.join(settings, p), 'utf8')),
    },
    extraMods: [{ name: ARSENAL.name, cs: coreParts(arsenal), cubeBlocks: cubeBlocks(arsenal) }],
    roots: { arsenal, settings },
  };
}

module.exports = { load, findRepo, ARSENAL, SETTINGS, PATCHES };
