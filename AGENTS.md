# GVK Weapons

## Agent skills

### Required skills

Load skills with the Skill tool before you read or edit what they cover, in every task, follow-ups included.

Baseline, loaded first for any task here (skip it for typos, README, CI or git housekeeping):
- `se-dev-kharak`: GVK server context, zones, factions, naming and the owner's workflow.

Triggers, loaded only when your task hits them:
- When you read or edit the mod C# (`CoreParts/` WeaponCore definitions, `VisualAmmo/`, `Source/`), load `se-dev-mod`. Add `se-mod-performance` only for code that runs every tick or on many blocks (update loops, damage handlers, grid scans).
- When you read or edit CoreParts definitions (`CoreParts/`) or work on WeaponCore behavior (targeting, point defense, turrets, ammo, damage, the WeaponCore API, the Studio's WeaponCore math), load `se-dev-weaponcore`. Lint with its `audit_coreparts.py`.
- When you need an engine signature or behavior the skills don't cover, load `se-dev-game-code` to look it up.
- When you work on models (`.blend`, `.mwm`, `.fbx`, `.hkt`, the Blender build scripts in `Source/*/tools/` and `builders/`), block icons (`Content/Textures/GUI/Icons`, `Content/Textures/Icons`) in Icon Studio or Blender, SEUT export or the Blender MCP, load `se-dev-seut`.
- When you read or edit the Python tools (`Source/*/tools/`, `Source/*/builders/`), load `python-guidelines`.
- When you read or edit the weapon groups' ship core data (`studio/data/shipcore_groups.js`), load `se-dev-shipcore`.
- When you write player-facing text (Workshop description, block descriptions, in-game text, release notes), load `elements-of-style`.
- When you edit AGENTS.md or CLAUDE.md, load `writing-for-agents`.

### Issue tracker

Issues are tracked in GitHub Issues for GV-Server-Mods/GVK-Weapons-Pack, via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Kharak Arsenal

Player weapons move one at a time to Kharak Arsenal (GV-Server-Mods/Kharak-Arsenal, public weapons mod, hub GVK-Settings#864); the Sentinel is there now as `KharakArsenal_SentinelTurret` (every Kharak Arsenal gun is `KharakArsenal_<Name>`, hub GVK-Settings#869). Here it keeps a hidden legacy block on the old id `SentinelTurret`, mounted on the NPC copy's WeaponCore definition (so one weapon setup serves both ids), and goes at a season wipe; a moved gun leaves the same kind of block. Its `_NPC` copy, the ammo overrides, assembler tabs and G-menu groups stay here. A CoreParts helper or ammo, sound, particle or material both mods define stays identical: `tests/test_arsenal_parity.js` checks it. The Weapon Studio reads Kharak Arsenal and Kharak's ModAdjuster patch on it (GVK_Settings) through `tools/mod_sources.js`; from a workspace, point `KHARAK_ARSENAL_DIR` and `GVK_SETTINGS_DIR` at the matching branches.

## Design and reference files

Keep the end result, toss the process (owner, 2026-12-14). Each model has one design doc, `Source/<item>/design.md`, rewritten as the item changes: what it is, its key decisions and why, the values that matter, known limits. Beside it go reference images up to about 5 MB each, 1 to 3 hero shots of the finished look, icons and tool data. Review renders (previews, before/after shots, check sheets, the owner's screenshots) and turn-by-turn work notes are session scratch, never in the repo; a decision made from one goes into the design doc as a line. Bigger sources (`.blend` work files, high-resolution reference sheets, videos) go in `C:\Users\blayl\source\reference\GVK_Weapons\<item>\`. Full rule: `~/.agents/AGENTS.md` §7.
