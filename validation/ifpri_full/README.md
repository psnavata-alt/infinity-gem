# IFPRI's standard CGE model at full size: the GAMS benchmark

This folder compares Infinity GEM with IFPRI's own GAMS model at full size: IFPRI's 2023 Philippine SAM with no aggregation, 41 activities, 42 commodities and 10 household groups. It is the full-size version of `validation/ifpri/` (a nine-sector condensation of the same SAM) and uses the same shocks, closures and comparable settings.

**Infinity GEM never runs or links to GAMS.** The comparison reads GAMS's saved results (`gams_ph/ifpri_results.csv`) with pandas. Rerunning IFPRI's model is optional and needs a GAMS installation.

## Contents

| File | What it is |
|---|---|
| `build_full_package.py` | Builds the package from the full SAM: `gams_ph/` (IFPRI's model with the Philippine data) and Infinity GEM's own results in `out/` |
| `gams_ph/ph_data.gms`, `gams_ph/sam_netted.csv` | The SAM and parameters in IFPRI's layout (writes `ph.gdx`); the SAM after IFPRI's netting rules (Infinity GEM's input) |
| `gams_ph/1DMODEL_PH.GMS`, `1MODEL_PH.DAT`, `1*.inc` | IFPRI's model files (GNU GPL v2), altered copies marked at the top and at each change (`gams_ph/NOTICE.md`) |
| `gams_ph/miles.opt` | MILES options: the Newton iteration limit raised from 100 to 1,000 (used only with MILES) |
| `gams_ph/ifpri_results.csv` | GAMS's results, as the model writes them; `compare_full.py` reads this file |
| `out/ifpri_results_full_GAMS_MILES_18Nov2026.csv` | The record copy of GAMS's results of 18 November 2026 (the same bytes as `gams_ph/ifpri_results.csv` as published) |
| `out/infinity_gem_results_full.csv`, `out/infinity_gem_results_full_split.csv` | Infinity GEM's results for the same runs, with its default (composite) trade margins and with IFPRI's margin treatment (`margins="split"`) |
| `out/comparison_full_infinity_gem_vs_ifpri.csv`, `..._split.csv` | The comparison tables: every result in % change from the base, both models, and the difference in percentage points |
| `out/sam2023_full.csv` | The full SAM as read |
| `compare_full.py` | The comparison; needs only Python with pandas |

## How to run

1. Infinity GEM's side (Python only): `python -X utf8 validation/ifpri_full/build_full_package.py [TARGET_DIR]`. It writes `gams_ph/` and `out/` in this folder, or in `TARGET_DIR`. It copies IFPRI's original GAMS files from a download of the public repository `uw-windc/IFPRI_model`, saved as `external/IFPRI_model-main/` at the root of this repository (not included here; the altered copies it produces are in `gams_ph/`). Rebuilt with version 0.4.5 on 3 December 2026, it reproduced every published file in `gams_ph/` and `out/` exactly (apart from line endings).
2. IFPRI's side (optional, GAMS): in `gams_ph/`, run `gams ph_data.gms`, then `gams 1DMODEL_PH.GMS` (PATH, IFPRI's default) or `gams 1DMODEL_PH.GMS --MCPSOLVER=MILES optfile=1`. The run solves the base and four shocks under two closures and writes `gams_ph/ifpri_results.csv`. Without GAMS, the published results are used.
3. Compare: `python -X utf8 validation/ifpri_full/compare_full.py [split] [TARGET_DIR]`. It writes `out/comparison_full_infinity_gem_vs_ifpri[_split].csv` and prints the key results and the largest differences.

## Shocks and closures

- **T1** world import price of chemicals and petroleum +10%; **T2** real construction investment −10%; **T3** remittances to households −10%; **T4** productivity of all agricultural activities +5%.
- **SAV:** saving rates fixed, investment adjusts. **INV:** real investment fixed, household saving rates adjust, the enterprise saving rate fixed.
- **Both:** CPI numeraire, flexible exchange rate, fixed foreign savings, fixed real government consumption and tax rates, full employment, mobile factors; one trading region, no factor nests, a Leontief top level, an LES with unit expenditure elasticities and a Frisch parameter of −1 (Cobb-Douglas), elasticities 0.8 (value added), 2.0 (Armington) and 2.0 (CET).

## Result (61 results per run, 8 runs: 488 comparisons)

| Infinity GEM's trade margins | Within 0.1 percentage points | Within 0.01 points | Largest gap |
|---|---|---|---|
| composite (the default) | 449 of 488 | 326 | 89.09 points (tobacco output under T4, INV closure) |
| split (IFPRI's treatment) | 485 of 488 | 454 | 0.18 points (real imports under T1, SAV closure: a units convention) |

Real GDP and real household consumption agree within 0.0034 percentage points with the default margins and within 0.0006 points with IFPRI's margin treatment.

## The GAMS run

IFPRI's model was solved with GAMS 54.5.0 and the MILES solver on 18 November 2026, under a free GAMS personal licence (research use; MILES is not one of the solvers whose benchmarks GAMS's licence restricts). All ten solves (the base and four shocks under each closure) report model status 1, an optimal solution (rows `STATUS, MODEL` of the results file). The author later reran the full-size benchmark by hand in GAMS Studio (1 December 2026) and obtained a results file identical to the published one, byte for byte (SHA-256 `14571e6df96bbc53f4840cf3c908d29b2c1fd2e99ad78fcd823c8b9fbc192b60`).

## Changes that make the package run in GAMS as built (18 November 2026)

The first full-size run found three faults in the package, fixed in `build_full_package.py`. No model equation is changed.

1. **A comment on the T4 line.** GAMS rejects a `*` comment in the middle of a line (Error 767); it now sits on its own line.
2. **Re-exports.** Recorded exports of machinery and electronics (`cmach`, ₱2,180.3 billion) exceed its domestic output (₱1,835.3 billion), which IFPRI's model refuses (ERREXPOUT). The excess, ₱345.070158 billion, is netted off both exports and imports in IFPRI's data, as Infinity GEM does internally. `gams_ph/sam_netted.csv` (Infinity GEM's input) keeps the re-exports, because Infinity GEM nets them itself.
3. **A division by zero in IFPRI's calibration.** The calibration of the Armington shift parameter `alphaq0` over the domain `$CM` divides by zero for an imported commodity with no domestic sales (`cocer`, and `cmach` after change 2). Its domain is now `$(CM AND CD)`, the domain of the ARMINGTON equation, the only equation that uses it (IFPRI's code already uses this form for the CET parameter).

Three additions let the package run without PATH and do not change PATH runs: the MCP solver is a command-line choice (PATH by default); every test solve starts from the saved base solution; and `miles.opt` raises MILES's iteration limit to 1,000.

## Licences

IFPRI's model files in `gams_ph/` are under the GNU General Public License, version 2 (see `gams_ph/NOTICE.md` and `LICENSES/GPL-2.0-only.txt`); the SAM is IFPRI's (CC BY 4.0; `NOTICE.md`); the Python scripts and the result tables are under the repository's MIT licence.
