---
title: Ammo cost method
covers:
  - studio/ammo_maths.js
  - studio/data/curation.js
  - studio/data/economy_values.js
  - Content/Data/Blueprints.sbc
  - tests/test_ammo_cost.js
checked: 2026-12-06
---

# Ammo cost method

How a GVK ship magazine's cost follows from its damage: the Server Price a player pays, the ingots and RUs in its blueprint, and its assembly time. Weapon Studio's Ammo Logistics tab runs this method (`computeAmmoMaths` in `studio/ammo_maths.js`), and `tests/test_ammo_cost.js` checks it against every live blueprint. Terms follow `GLOSSARY.md`.

**The rule in one line:** a magazine costs 0.5 SC per point of its Priced Damage, times its Price Tier. Cost per shell follows damage per shell, so the cost of a minute of fire follows the weapon's average damage per second.

## Sources

The method was spread across four places. This page reconciles them; hub GVK-Settings#852 holds the history.

**Weapon Studio is the source of truth** (owner, 2026-12-06). The workbook is retired: nobody updates it, and a cost it disagrees with is the Studio's. The copies are kept for reference only, where they were found: `OneDrive\Documents\GVK Ship Weapon Scales Kharak.xlsx`, `OneDrive\Documents\Space Engineers\GV Kharak\GVK Ship Weapon Scales Kharak.xlsx`, `Downloads\GVK Ship Weapon Scales Kharak.xlsx` and `OneDrive\Documents\Kharak Store Prices.xlsx`, all under the owner's user folder.

| Source | Date | What it holds | Used for |
|---|---|---|---|
| `GVK Ship Weapon Scales Kharak.xlsx`, OneDrive `Documents\Space Engineers\GV Kharak` | 2026-09-02 | Google Sheets export: Calculations (damage per shot), Ammo Maths (price, recipe, volume, craft time), Components (ingot values) | Same formulas as the 2026-09-29 copy; its cached values are `#N/A` |
| Same workbook, `Downloads` | 2026-09-29 | Identical formulas and inputs, with computed values | The workbook of record until it was retired; reference only |
| Same workbook, OneDrive `Documents` | 2026-04-24 | Older copy | Not read: OneDrive holds it online only and was not running |
| `Kharak Store Prices.xlsx` | 2026-02-10 | The Google sheet the workbook imports ingot and component values from (`IMPORTRANGE` → `Price_List`) | Not read (online only). The imported values are cached in the workbook and copied into `studio/data/economy_values.js` |
| Weapon Studio, `studio/ammo_maths.js` | 2026-09-30 to now | A port of the Ammo Maths tab | **The method's home**: the newest logic, and the one the tests run |

Where they agree: the price and recipe formulas (Baseline price, Server Price, Recipe Budget, the ingot split, every rounding step) are the same in the workbook and the Studio. The RU count matched too until the owner's 2026-12-06 decision moved it to the RU value (Decisions, 4).

Where they differ, and which wins:

| Topic | Workbook | Studio | Method |
|---|---|---|---|
| Damage per round | Its own simple model (base + detonation, fragments × count) from typed-in values | Parsed from CoreParts: area damage on a solid hull, TimedSpawns drones, anti-missile blasts not counted | **Studio**: it reads the definitions the server runs, and the workbook's typed values have gone stale (5.56 mm, Longsword) |
| Hit chance (`ChanceToHit`) | Weights each round's own damage and its fragments' damage | Dropped in the 2026-09-30 port with no recorded reason | **Workbook**: restored in the Studio as Hit Chance and Fragment Hit Chance. The live Hydra, Griffin, flak and Falcon blueprints match only with it |
| Volume, mass, craft time | Volume = damage ÷ a typed damage density; craft time = ROUND(volume^0.75) | Baseline curves on damage × a per-magazine multiplier seeded from the SBC | **Studio**: the 2026-09-30 rework replaced the densities and the craft-time override on purpose (Weapon Studio design document, Workspace 3). The workbook formula matches 6 of 15 live craft times; the Studio matches all 15 |

## Inputs

| Input | Value | Where it lives |
|---|---|---|
| Baseline Magazine | Gatling 25 mm KE x30 (`NATO_25x184mm`), 3,000 damage | Balance Matrix (`DEFAULT_BALANCE_MATRIX`, `studio/app.js`) |
| Baseline Magazine price | 1,500 SC, so 0.5 SC per point of damage | Balance Matrix |
| Hybrid discount | 0.75, for ammo with WeaponCore `HybridRound` (part of each shot is paid in power) | Balance Matrix |
| Assembler efficiency | 3 (the server's assembler efficiency multiplier) | Balance Matrix |
| RU Share | 0.75: relic ammo pays 75% of its recipe's value in RUs and 25% in ingots | Balance Matrix |
| Ingot values | Iron 1, Nickel 23, Silicon 11, Cobalt 123, Silver 325, Magnesium 1,032, Gold 1,665, Platinum 34,312, Uranium 109,647; CU 21,929.4; RU 2,192.94 SC | `studio/data/economy_values.js`, from the store price sheet |
| Per magazine: Reference Ammo, Hit Chance, Fragment Hit Chance, Price Tier, relic (RUs on or off), base composition weights, size, mass and craft multipliers | See Curation | `studio/data/curation.js` (magazines) |
| Per round: damage | CoreParts `BaseDamage`, area damage, fragments | `CoreParts/*.cs`, parsed by the Studio |

Price Tiers: Standard 1.0; AP, heavy shell or plasma 1.1; railgun 1.2; rockets, missiles and torpedoes 1.25; MIRV and drone 1.5.

## Formulas

Excel rounding throughout: `ROUND` rounds half away from zero, and a negative digit count rounds left of the decimal point.

1. **Priced Damage** (per magazine) = (own damage × Hit Chance + fragment damage × Fragment Hit Chance) × rounds per magazine.
   - Own damage is the round's direct plus area damage on a large-grid hull; fragment damage counts every fragment hitting. An area blast that only harms missiles (1 hp or less per block, with a `HealthHitModifier`) counts 0.
   - Hit Chance: Hydra and Griffin 0.75, because point defence can stop them. Fragment Hit Chance: flak shrapnel 0.25, Falcon guns 0.5. Everything else is 1.
2. **Baseline price** = 1,500 SC × Priced Damage ÷ 3,000 × (0.75 if hybrid).
3. **Server Price** = Baseline price × Price Tier, rounded to two significant figures: `ROUND(x, 2 − (1 + INT(LOG10(x))))`.
4. **Recipe Budget** = Baseline price × Price Tier × 3, rounded at the same place as the Server Price (the second significant figure of the price, not of the budget). The server's assembler efficiency cuts ingot use to a third, so the recipe is inflated to cancel it; players still pay the Server Price.
5. **RUs** (relic ammo only) = `ROUND(Recipe Budget × 0.75 ÷ RU value, 1)`, so RUs make up 75% of the recipe's value. Their cost, `ROUND(RUs × RU value, 0)`, comes off the budget: **ingot budget** = Recipe Budget − RU cost, the other 25%. Non-relic ammo has no RU line, and the whole budget goes to ingots.
6. **Ingots.** Each ingot in the base composition gets a share by value: `share = ROUND(ingot value × weight, 0) ÷ Σ of the same over the composition`. Its amount is `ROUND(share × ingot budget ÷ ingot value, 1)` kg.
7. **Assembly time** = `13 s × (Priced Damage ÷ 3,000)^0.5 × craft multiplier`, rounded to whole seconds, at least 1 s. The craft multiplier keeps each magazine's assembly time where the owner set it when its damage changes.
8. Volume and mass follow the same pattern (`30 L × ratio^0.6 × size multiplier`, `30 kg × ratio × mass multiplier`). They size cargo and inventory, not cost.

## Worked examples

One per ammo family, as the Studio computes them. Each matches its live blueprint.

**Standard kinetic: Gatling 25 mm KE x30 (the Baseline Magazine).** 100 damage × 30 rounds = 3,000. Baseline price 1,500 SC; Price Tier 1.0, so the Server Price is 1,500 SC and the Recipe Budget 4,500 SC. Composition Magnesium 3, Iron 40, Nickel 10 has values 3,096 + 40 + 230 = 3,366. Magnesium = ROUND(3,096 ÷ 3,366 × 4,500 ÷ 1,032, 1) = 4; Iron 53.5; Nickel 13.4. Assembly 13 s × 1^0.5 × 1 = 13 s.

**AP shell: Light Cannon 155 mm AP.** 6,000 damage; Baseline price 3,000 SC; × 1.1 = 3,300 SC; Recipe Budget 9,900 SC. Composition Mg 4, Fe 40, Ni 10, Co 6 (values 4,128 + 40 + 230 + 738 = 5,136): Mg 7.7, Fe 77.1, Ni 19.3, Co 11.6. Assembly 13 × 2^0.5 = 18.4 s × 1.1966 = 22 s.

**Relic ammo with RUs: Heavy Cannon 480 mm APHE.** 80,000 damage; Baseline price 40,000; × 1.1 = 44,000 SC; Recipe Budget 132,000 SC. RUs = ROUND(132,000 × 0.75 ÷ 2,192.94, 1) = 45.1, costing ROUND(45.1 × 2,192.94) = 98,902 SC, which leaves 33,098 SC for ingots. Mg 4, Fe 40, Co 6, Ag 1 (5,231): Mg 25.3, Fe 253.1, Co 38, Ag 6.3. Assembly 13 × 26.67^0.5 = 67.1 s × 2.2344 = 150 s.

**Hybrid round: Railgun 50 mm FeW.** 66,500 damage × 0.5 × 0.75 hybrid = 24,937.5 SC Baseline price; × 1.2 = 29,925, so the Server Price is 30,000 SC; the budget 89,775 rounds at the thousands to 90,000 SC. RUs 30.8 (67,543 SC); ingots on 22,457 SC: Mg 3.3, Fe 33.1, U 0.2, Co 5, Ag 0.8. Assembly 61.2 s × 0.6209 = 38 s.

**Missile with a Hit Chance: Griffin HE.** Own damage 12,001 (1 direct + 12,000 blast) × 0.75 = 9,000.75. Baseline price 4,500.4; × 1.25 = 5,625.5, so the Server Price is 5,600 SC; the budget 16,876.4 rounds at the hundreds to 16,900 SC. Mg 8.3, Fe 83, Pt 0.2, Si 8.3, Au 0.6. Assembly 22.5 s × 1.5099 = 34 s.

**Fragments with a Fragment Hit Chance: Falcon Gunship drone.** Own damage 20,001 + fragment damage 650,000 × 0.5 = 345,001. Baseline price 172,500.5; × 1.5 = 258,750.75, so the Server Price is 260,000 SC and the budget 780,000 SC. RUs 266.8 (585,076 SC); ingots on 194,924 SC: Mg 95.8, Fe 957.5, Pt 2.4, Si 95.8, Au 7.2. Assembly 139.4 s × 1.9224 = 268 s.

## Where the live blueprints differ

12 of 15 ship magazines with a blueprint match the method exactly. These 3 don't. The blueprints are left as they are: changing a price or recipe is a balance call for the owner. `tests/test_ammo_cost.js` keeps this list honest.

| Magazine | Live Server Price (recipe value ÷ 3) | Method | Why |
|---|---|---|---|
| Interior/Sidearm 5.56 mm KE x30 (`NATO_5p56x45mm`) | ~730 SC (Mg 2, Fe 20.5, Ni 5.1) | 380 SC (Mg 1, Fe 10.3, Ni 2.6) | `Ballistics_Interior` `BaseDamage` went 50 → 25 in 2023-05; the blueprint and the workbook still use 50 |
| Flak 100 mm PROX (`MediumCalibreAmmo`) | ~2,000 SC (Mg 4.7, Fe 46.7, Ni 11.7, Co 7) | 1,500 SC (Mg 3.5, Fe 35, Ni 8.8, Co 5.3) | The workbook counted the Proximity shell's own 1,000 damage, which deals nothing to grids (`Grids` scales 0); the method counts only its 30 fragments × 400 × 0.25. Priced on Impact Flak instead (4,000), the method gives today's 2,000 SC |
| Longsword MIRV (`Missiles_Siege`) | ~103,000 SC (RUs 10.6, Mg 140.9, Fe 1,408.6, Pt 3.5, Si 140.9, Au 10.6) | 130,000 SC (RUs 130, Mg 46.6, Fe 466.3, Pt 1.2, Si 46.6, Au 3.5) | Fragments went 8 → 10 on 2025-01-03; the blueprint and the workbook still use 8 |

Every live assembly time matches the method, because each craft multiplier was seeded from its blueprint.

## Decisions

The owner settled four of the five questions on hub GVK-Settings#852 (2026-12-06):

1. **Hit chances**: kept (Hydra and Griffin 0.75, flak shrapnel 0.25, Falcon guns 0.5). The live blueprints were priced with them; the Studio port had dropped them.
2. **Which flak mode prices the shell**: still open, with the flak clip choice (hub GVK-Settings#845). Both modes fire the same shell, so it has one price. On Proximity (the method's default Reference Ammo) it costs 1,500 SC; on Impact, 2,000 SC, today's price.
3. **The MAC's Price Tier**: 1.0. The blueprint, exported at 1.1 (about 827,000 SC), is repriced to 750,000 SC.
4. **RUs**: "Relic ammos cost should be 75% RU and 25% remaining components by SC or dollar value." The workbook counted RUs at the CU value (21,929.4), ten times the RU value they are costed at, so they made up only about 7.5% of a relic recipe. The method now counts them at the RU value, and every relic blueprint is repriced to it.
5. **The workbook**: retired. Weapon Studio is the source of truth (see Sources), and blueprints follow the CoreParts damage the server runs.
