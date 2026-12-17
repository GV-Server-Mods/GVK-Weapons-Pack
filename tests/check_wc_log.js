// Runbook G11 (hub GVK-Settings#845): WeaponCore's debug.log from setk's engine has no definition errors.
// setk test runs this with the unit tests ([tests] command in setk.ini), before the scenarios, so it reads the log
// of the engine's last load; the first setk test on a new checkout has no log yet and skips. Mod code cannot read
// the file (the whitelist bans file access), so this lives outside the game.
'use strict';
const fs = require('fs');
const path = require('path');

// Lines WeaponCore writes on every GVK_Weapons load (Ash-LikeSnow/WeaponCore 6e01748):
// - "has the vanilla subtype" / "was overriden": a GVK definition replaces a vanilla weapon
//   (SessionModHandlers.cs:156, SessionInit.cs:359).
// - Proximity Flak's 10 m collision size: its burst is meant to be that wide (runbook G10).
// - "creating new storage": the first time a handheld (the Griffin launcher) is equipped, WeaponCore starts
//   tracking its loaded ammo (WeaponHand.cs:131).
// - "Invalid PartState Loaded, Re-init": a newly built custom turret controller's settings record starts empty
//   (ControlData.cs:38); saved settings survive a reload (scenario wc-turret-controller-reload).
// - The Thor's barrels recoil as custom child parts of a vanilla turret subpart, so WeaponCore updates the world
//   matrix of all its subparts every tick (PlatformInit.cs:257, a known CPU cost of the model, hub GVK-Settings#876).
const NORMAL = new RegExp(' - (Logging Started|WC Version: \\d+'
  + "|WeaponDef '[^']+' has the vanilla subtype \\S+ with: a different part name"
  + "|WeaponDef '[^']+' was overriden for \\S+! prev prio: -2147483648 --> new prio: 0, old mod: \\S+, new mod: GVK_Weapons"
  + '|Proximity Flak has large largeCollisionSize: 10 meters'
  + '|creating new storage for: loading:True - isMe:True - \\d+\\[\\d+\\] - AdvancedHandHeldLauncherItem'
  + '|Invalid PartState Loaded, Re-init'
  + '|\\[(KharakArsenal_ThorTurret(_NPC)?|ARYXHurricaneCannon)\\] - type:Animation - part\\[salvo_barrel_[12]\\] is forcing NeedsWorld on all subparts)');

function newestLog() {
  const kit = process.env.SETK_HOME;
  if (!kit) return null;
  const sims = path.join(kit, 'out', 'sim');
  const prefix = path.basename(path.resolve(__dirname, '..')) + '-';
  let best = null;
  for (const name of fs.existsSync(sims) ? fs.readdirSync(sims) : []) {
    if (!name.startsWith(prefix)) continue;
    const storage = path.join(sims, name, 'Storage');
    if (!fs.existsSync(storage)) continue;
    for (const folder of fs.readdirSync(storage).filter(f => f.endsWith('_CoreSystems'))) {
      const log = path.join(storage, folder, 'debug.log');
      if (!fs.existsSync(log)) continue;
      const time = fs.statSync(log).mtimeMs;
      if (!best || time > best.time) best = { log, time };
    }
  }
  return best && best.log;
}

const log = newestLog();
if (!log) {
  console.log('check_wc_log: no WeaponCore debug.log from setk\'s engine yet (run setk test once more)');
  process.exit(0);
}
const lines = fs.readFileSync(log, 'utf8').split(/\r?\n/).filter(l => l.length > 0);
if (!lines.some(l => l.includes('WC Version:'))) {
  console.log(`check_wc_log: ${log} has no WC Version line: WeaponCore did not finish loading`);
  process.exit(1);
}
const bad = lines.filter(l => !NORMAL.test(l));
if (bad.length) {
  console.log(`check_wc_log: ${bad.length} unexpected WeaponCore log lines in ${log}:\n${bad.slice(0, 20).join('\n')}`);
  process.exit(1);
}
const replaced = lines.filter(l => l.includes('was overriden')).length;
console.log(`check_wc_log: ${lines.length} lines, ${replaced} vanilla weapons replaced by GVK_Weapons, no errors`);
