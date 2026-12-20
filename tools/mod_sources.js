// The Mod Source the Studio data is built from: GVK_Weapons' CoreParts and SBC. GVK_Weapons is the only source of
// Kharak's guns, Kharak Arsenal's included (hub GVK-Settings#871): the public mod is generated from this repo.
// Used by tools/export_snapshots.js, tools/validate_studio_data.mjs and the tests.
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');

// CoreParts/*.cs, animation files left out (the parser skips them and they hold no Studio data)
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

// Arguments for SourcePipeline.buildStudioData(cs, sbc, curation)
function load() {
  const data = path.join(ROOT, 'Content', 'Data');
  return {
    cs: coreParts(ROOT),
    sbc: {
      magazines: ['AmmoMagazines_Ship.sbc', 'AmmoMagazines_Handheld.sbc'].map((f) => fs.readFileSync(path.join(data, f), 'utf8')),
      blueprints: fs.readFileSync(path.join(data, 'Blueprints.sbc'), 'utf8'),
      cubeBlocks: cubeBlocks(ROOT),
    },
  };
}

module.exports = { load };
