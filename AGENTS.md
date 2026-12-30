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
- When you work on models (`.blend`, `.mwm`, `.fbx`, `.hkt`, the Blender build scripts in `Source/*/tools/` and `builders/`), block icons (`Content/Textures/GUI/Icons`, `Content/Textures/Icons`) in Icon Studio or Blender, SEUT export or the Blender MCP, load `se-dev-blender`.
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

This repo is the only source of Kharak Arsenal guns (GV-Server-Mods/Kharak-Arsenal, the public weapons mod, hub GVK-Settings#871). Kharak Arsenal is generated from here by its `tools/Export-FromServerPack.ps1`, which copies the guns on its export list and applies its one public-changes file (vanilla parts, public names, vanilla G-menu tabs). Kharak never loads Kharak Arsenal: the same ids twice would clash.

- **Fix a gun here**, with Kharak's values (Prototech parts, `*Gatling*` style names, variant groups), then run the export in Kharak-Arsenal and commit both. Its `-Check` mode fails while the two disagree.
- **Ids:** every Arsenal gun is `KharakArsenal_<Name>` with a Public `_NPC` copy (hub GVK-Settings#869). The Sentinel is `KharakArsenal_SentinelTurret`, the Avenger `KharakArsenal_AvengerTurret` (hub GVK-Settings#868), the Thor (the Hurricane until then) `KharakArsenal_ThorTurret` (hub GVK-Settings#876), the Anubis (the Apollo until then) `KharakArsenal_AnubisTurret` (hub GVK-Settings#866), the Osiris (the Artemis until then) `KharakArsenal_OsirisRailgun` (hub GVK-Settings#849). Each gun's WeaponCore definitions mount the player block, the NPC copy and a hidden legacy block on the old player id (the Sentinel's `SentinelTurret`, "*Gatling* Legacy Turret"; the Avenger's `GVK_AvengerGatlingTurret`, "*Gatling* Legacy PD Turret"; the Thor's `ARYXHurricaneCannon`, "*H.Cannon* Legacy Turret"; the Anubis's `ARYXRailgunTurret`, "*Railgun* Legacy Turret"; the Osiris's `ARYXRailgun`, "*Railgun* Legacy Gun"; all go at a season wipe). An old NPC id gets no legacy block: NPC content moves to the new id (owner, 2026-12-13). The export keeps only the player mount.
- **Names:** a gun's files, folders, models, icons, particles, Blender scenes and docs take its current name (Thor, Osiris, Anubis); only the server's save-referenced SubtypeIds keep old ones, such as `ARYXHurricaneCannon`, `ARYXRailgunTurret` and `ARYXRailgun` (owner, 2026-12-20). The Heavy Cannon shell keeps its 480mm name, which players have used for years (owner, 2026-12-23, hub GVK-Settings#912). Rename a shipped model by re-exporting it, or by rewriting the names inside its `.mwm` when its .blend no longer exports cleanly.
- **Adding a gun:** rename its block to `KharakArsenal_<Name>` here (keeping a hidden legacy block on the old id), then add it to Kharak-Arsenal's export list and public-changes file. `tests/test_arsenal_source.js` checks each gun's copies here.

## Design and reference files

Commit the source of every live model under `Source/<item>/`, whatever its size, in the same pull request as the model: its finished `.blend`, small-grid version included, its build scripts and the `.blend` files they start from (owner, 2026-12-26). In a public repo, check each `.blend` for packed images first: the owner's concept art and game screenshots stay local.

Keep the end result, toss the process (owner, 2026-12-14). Each model has one design doc, `Source/<item>/design.md`, rewritten as the item changes: what it is, its key decisions and why, the values that matter, known limits. Beside it go reference images up to about 5 MB each, 1 to 3 hero shots of the finished look, icons and tool data. Review renders (previews, before/after shots, check sheets, the owner's screenshots) and turn-by-turn work notes are session scratch, never in the repo; a decision made from one goes into the design doc as a line. Trial `.blend` files, high-resolution reference sheets and videos go in `C:\Users\blayl\source\reference\GVK_Weapons\<item>\`. Full rule: `~/.agents/owner-rules/design-files.md`.
