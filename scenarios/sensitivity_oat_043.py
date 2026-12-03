"""Infinity GEM 0.4.3 (25 Nov 2026): one-at-a-time sensitivity of the central 2026 case under the default "0.4.3
recommended" (the own SAM v1.1, the Q3 2026 public-works shock, the BSP rule "pamph" in the lag form, theta 1.5), on the default
poverty base (FIES 2025): the source of section 6 of the Assumptions page (model/assumptions on the project's website) since 0.4.3,
as scenarios/sensitivity_oat_041.py is for 0.4.1. NOT FOR CITATION: research only; no default, setting, check or document is
changed by this script.

Each case changes ONE choice from the default through existing options only (DynamicCGE keyword arguments passed through
scenarios/combined_revised.Runs(**engine), existing elasticity sets, existing public-capital and BSP-rule options); everything else,
the other fitted values included, is held (no re-fit). The numbers are scenarios/central_case_04.headline(). The 0.4.1 table's
cases keep their test values, so the two tables compare row by row; the new rows take their values from the sources named in CASES
(the Assumptions page's section 2, guide 08, or the estimate a value comes from). Rows with no sourced range are run as diagnostics
and marked so. The case counts the new poor with PSA's FIES microdata, which you download yourself (data/raw/fies/README.md).

Public version: the central case's reference results (checks/reference_043F_central.json) are not in this repository; without
them the "change vs default" columns are left empty and the default case's reproduction check is not made (run the case "default"
and compare with it). The wage-curve calibration table that the cases wc_lo and wc_hi read (WC_FILE) is published since 0.4.5
as infinity_gem/calibration/wage_curve_calibration_20261111_ownv10.csv; if it is missing, those two cases are reported NOT RUN,
with the reason, and every other case runs.

Run (from anywhere; each worker one process; a case is about 6-15 minutes):
  python -X utf8 -u scenarios/sensitivity_oat_043.py cases=default,hoard0,...  tag=w1   the own SAM v1.1 cases (CASES below)
  python -X utf8 -u scenarios/sensitivity_oat_043.py sam=ifpri tag=w4                    the SAM case (IFPRI's 2023 SAM, every 0.4.3
                                                                                         value passed explicitly; separate process)
  python -X utf8 -u scenarios/sensitivity_oat_043.py collect                             CSV and Markdown table from the case files
  python -X utf8 -u scenarios/sensitivity_oat_043.py list                                the cases and their values (no model run)
Outputs (outputs/sensitivity_oat_043/, or your own runs folder where outputs/ cannot be written): case_<case>.json (one per case),
run_<stamp>_<tag>.log, and with 'collect' SENSITIVITY_one_at_a_time_0.4.3_25Nov2026.csv and SENSITIVITY_table_0.4.3_25Nov2026.md.
"""
import gc
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                       # scenarios/ -> the project folder
ARGV = sys.argv[1:]
ARGS = dict(a.split("=", 1) for a in ARGV if "=" in a)
MODE = "collect" if "collect" in ARGV else ("list" if "list" in ARGV else "run")
IFPRI = ARGS.get("sam") == "ifpri"
for p in (str(ROOT), str(ROOT / "scenarios"), str(ROOT / "preshock")):
    if p not in sys.path:
        sys.path.insert(0, p)
# the default poverty base (FIES 2025, since 18 Nov 2026) and each setting's own SAM and shock vintage: no overrides
os.environ.pop("INFINITY_GEM_FIES_BASE", None)
for v in ("INFINITY_GEM_SAM_VERSION", "INFINITY_GEM_SETTING", "INFINITY_GEM_SCENARIO_ENGINE", "INFINITY_GEM_SCENARIO_PESO", "INFINITY_GEM_OIL_SOURCE", "INFINITY_GEM_PW_VINTAGE"):
    os.environ.pop(v, None)
if IFPRI:
    # as scenarios/sensitivity_oat_041.py: the 2026 scenarios modules on IFPRI's SAM FIRST (central_case_04 sets INFINITY_GEM_SCENARIO_SAM=own at import)
    os.environ["INFINITY_GEM_SCENARIO_SAM"] = "ifpri"
    os.environ["INFINITY_GEM_SETTING"] = "0.3 recommended"      # 0.4.3 is defined on Infinity GEM's own SAM only; its values are passed explicitly
    os.environ["INFINITY_GEM_SCENARIO_ENGINE"] = ""
    os.environ["INFINITY_GEM_PW_VINTAGE"] = "q3"                # 0.4.3's public-works shock (PSA's Q3 2026 release), as the default case
    import _common                                      # noqa: E402,F401
    import combined_revised                             # noqa: E402,F401
if MODE == "run":
    import central_case_04 as CC                        # noqa: E402
    import combined_revised as CR                       # noqa: E402
    import _common                                      # noqa: E402
from infinity_gem import paths, settings                    # noqa: E402
from infinity_gem.elasticities import elasticity_set, short_run_cet   # noqa: E402
from infinity_gem.monetary import rule as bsp_rule          # noqa: E402

OUT = paths.output_dir("sensitivity_oat_043")           # case files, logs and the collected tables
OUT.mkdir(parents=True, exist_ok=True)
SET ="0.4.3 recommended"
# public version: the central case's reference results (checks/reference_043F_central.json) are not in this repository;
# without them the "change vs default" columns are left empty (run the case "default" and compare with it)
_REF_FILE = ROOT / "checks" / "reference_043F_central.json"
REF = json.loads(_REF_FILE.read_text(encoding="utf-8")) if _REF_FILE.exists() else None
C43 = settings.OPTION_C_043
KEYS = ("GDP gap 2026 (%)", "GDP gap 2027 (%)", "growth effect 2026 (pp)", "inflation 2026, PSA weights (pp)",
        "policy-rate gap 2026 (pp)", "policy-rate gap 2027 (pp)", "new poor 2026 (M)", "new poor 2027 (M)",
        "public-works multiplier 2026")
EXTRA = ("jobs 2026 (%)", "household consumption 2026 (%)", "investment 2026 (%)", "consumer prices 2026, PSA weights (%)",
         "GDP gap 2025 (%)", "real-rate gap 2026 (pp)", "BSP rule: iterations, converged", "employment-cap fallback years (EF1)")
PESO_KEY = "peso 1% weaker in 2026 alone: consumer prices 2026, PSA weights (%)"

# --- sourced values -----------------------------------------------------------------------------------------------------------
# Wage curve (beta): outputs/wage_curve_calibration_20261111_ownv10.csv, the file 0.4.x's beta 9.9835 comes from ("central (e)",
# e = 0.713, s.e. 0.112, preshock/okun.py); its rows at e - 2 s.e. and e + 2 s.e.; and the international wage-curve elasticity the
# same note cites (Blanchflower and Oswald 1994: about -0.1), turned into a beta by the note's own formula, elasticity = -beta x
# u0 / (1 - u0) at u0 = 0.039 (PSA LFS, August 2025; scenarios/calibrate_wage_curve.py line 97).
WC_FILE = ROOT / "infinity_gem" / "calibration" / "wage_curve_calibration_20261111_ownv10.csv"   # published since 0.4.5
U0 = 0.039
BETA_BO = 0.1 * (1 - U0) / U0
# Depreciation and capital (docs/guides/08_PARAMETERS_AND_SOURCES.md, section 1): PWT 11.0 main file delta 4.64% (2023); IMF ICSD 2021
# Manual, Table 1: 5.40% (private, middle income, 2016). Rent-earning capital / GDP: IMF ICSD private + PPP 1.69 (2019, current
# pesos); PWT 11.0 total capital 2.42 (2023, current prices; includes public capital, so an upper bound).
DEP_PWT_DELTA, DEP_ICSD = 0.0464, 0.0540
KY_ICSD_PRIVATE, KY_PWT_TOTAL = 1.69, 2.42


# public version: the wage-curve calibration table is published (WC_FILE). If it is missing, the two cases that read it
# (WC_CASES) are reported NOT RUN, with the reason (WC_NEEDS); every other case runs as before.
WC_CASES = ("wc_lo", "wc_hi")
WC_NEEDS = (f"the wage-curve calibration table infinity_gem/calibration/{WC_FILE.name} (the calibration of 11 Nov 2026 "
            "on the own SAM v1.0, published with this repository; scenarios/calibrate_wage_curve.py writes a table of "
            "this form, named with the date of its run)")


def _wc(row: str) -> float | None:
    if not WC_FILE.exists():
        return None
    import pandas as pd
    return float(pd.read_csv(WC_FILE, index_col=0).loc[row, "beta"])


def _wc_tried(row: str, what: str) -> str:
    """The 'value tried' label of a wage-curve case; NOT RUN (with the reason) without the calibration table."""
    v = _wc(row)
    return f"NOT RUN ({what}): needs {WC_NEEDS}" if v is None else f"{v:.3f} ({what})"


def _theta(t):
    mo = settings.option_c_kwargs(SET)["monetary"]
    return dict(mo, theta=float(t))


def _rule(name, expected):
    return {"rule": bsp_rule(name, expected=expected), "theta": float(C43["monetary"]["theta"])}


def _activities():
    from infinity_gem.sam import SAM
    return SAM.load(paths.sam_own(settings.sam_version(SET))).accounts("a")


def _va_uniform(v):
    el = elasticity_set("ph")
    return dict(el, sigma_va={a: float(v) for a in sorted(set(_activities()) | set(el["sigma_va"]))})


D = {"h": C43["hoarding"], "htm": C43["sr_consumption"]["htm"], "oil": C43["sr_oil_pass"], "s": C43["sr_markup_gap"],
     "beta": C43["wage_curve"], "theta": C43["monetary"]["theta"], "erpt": C43["sr_erpt"]}
# case: dict(group, choice, tried, default, source of the value tried, pc = Runs' public-capital name, eng = engine kwargs (a function),
#            peso = also run the peso diagnostic). group: "0.4.1 row" (redone, same test value), "new row" (sourced), "0.4.3 choice"
#            (the two values 0.4.3 added), "diagnostic" (no sourced range: not for the page)
CASES = {
    "default": dict(group="default", choice="default (0.4.3 recommended)", tried="-", default="-", source="settings.OPTION_C_043",
                    pc="low", eng=lambda: {}, peso=True),
    # ---- the 0.4.1 table's rows, same test values ----
    "hoard0": dict(group="0.4.1 row", choice="labour hoarding", tried="0 (none)", default=f"{D['h']:.3f}",
                   source="range 0 to 1 (Assumptions page, section 2); 0.4.1 table's value", pc="low", eng=lambda: {"hoarding": 0.0}),
    "hoard099": dict(group="0.4.1 row", choice="labour hoarding", tried="0.99 (the engine allows h < 1)", default=f"{D['h']:.3f}",
                     source="range 0 to 1; 0.4.1 table's value", pc="low", eng=lambda: {"hoarding": 0.99}),
    "htm03": dict(group="0.4.1 row", choice="hand-to-mouth share", tried="0.3", default=f"{D['htm']:.3f}",
                  source="range 0 to 1; 0.4.1 table's value", pc="low", eng=lambda: {"sr_consumption": {"htm": 0.3}}),
    "htm06": dict(group="0.4.1 row", choice="hand-to-mouth share", tried="0.6", default=f"{D['htm']:.3f}",
                  source="range 0 to 1; 0.4.1 table's value", pc="low", eng=lambda: {"sr_consumption": {"htm": 0.6}}),
    "oil06": dict(group="0.4.1 row", choice="within-year oil pass-through", tried="0.6", default=f"{D['oil']:.3f}",
                  source="range 0 to 1; 0.4.1 table's value", pc="low", eng=lambda: {"sr_oil_pass": 0.6}),
    "oil10": dict(group="0.4.1 row", choice="within-year oil pass-through", tried="1.0", default=f"{D['oil']:.3f}",
                  source="range 0 to 1; 0.4.1 table's value", pc="low", eng=lambda: {"sr_oil_pass": 1.0}),
    "bspoff": dict(group="0.4.1 row", choice="BSP policy rule", tried="off", default="on (pamph, lag form, theta 1.5)",
                   source="alternative on the Assumptions page: no monetary policy response (page section 3)", pc="low", eng=lambda: {"monetary": None}),
    "theta07": dict(group="0.4.1 row", choice="BSP rule: link theta", tried="0.7", default="1.5",
                    source="DSGE milestone 25, 90% band 0.72-2.23, set on 23 Oct 2026 (0.7 low, 2 high; dynamic.py)",
                    pc="low", eng=lambda: {"monetary": _theta(0.7)}),
    "theta2": dict(group="0.4.1 row", choice="BSP rule: link theta", tried="2", default="1.5",
                   source="DSGE milestone 25, 90% band 0.72-2.23 (as theta07)", pc="low", eng=lambda: {"monetary": _theta(2.0)}),
    "unemp_lm": dict(group="0.4.1 row", choice="who can lose jobs", tried="low and medium skills only", default="all skills",
                     source="alternative on the Assumptions page (page section 3); the '0.2 published' closure", pc="low",
                     eng=lambda: {"short_run_unemployed": settings.SHORT_RUN_UNEMPLOYED["0.2 published"]}),
    "arm_gtap": dict(group="0.4.1 row", choice="import substitution (Armington) elasticities", tried="GTAP set",
                     default="Philippine set (Kapuscinski and Warr 1999 where valid, GTAP elsewhere)",
                     source="alternative on the Assumptions page (page section 2; guide 08 section 3)", pc="low",
                     eng=lambda: {"elasticities": elasticity_set("gtap")}),
    "cobbd": dict(group="0.4.1 row", choice="household demand", tried="Cobb-Douglas (fixed budget shares)",
                  default="LES (Briones et al. 2023)", source="alternative on the Assumptions page; the '0.2 published' demand", pc="low",
                  eng=lambda: {"les": None}),
    "pc_high": dict(group="0.4.1 row", choice="return on public capital", tried="high (phi 0.122, KG/GDP 0.296)",
                    default="low (phi 0.083, KG/GDP 0.397)", source="Bom and Ligthart 2014; IMF ICSD 2019 (page section 2)",
                    pc="high", eng=lambda: {}),
    "pc_off": dict(group="0.4.1 row", choice="return on public capital", tried="off (phi 0: no output effect)",
                   default="low (phi 0.083, KG/GDP 0.397)", source="0.4.1 table's case (as there: phi 0)", pc="low",
                   eng=lambda: {"public_capital": dict(phi=0.0, kg_gdp=settings.PUBLIC_CAPITAL["low"]["kg_gdp"])}),
    "bsp_current": dict(group="0.4.1 row", choice="BSP rule: expected inflation", tried="this year's (rule 'pamph', expected 'current')",
                        default="last year's (expected 'lag')", source="the 0.4.1 page's second table (0.4.0's form of the rule)",
                        pc="low", eng=lambda: {"monetary": _rule("pamph", "current")}),
    # ---- the four choices not yet tested, sourced values ----
    "wc_lo": dict(group="new row", choice="wage curve (beta)", tried=_wc_tried('larger job loss (e + 2 s.e.)', "Okun e + 2 s.e."),
                  default=f"{D['beta']:.3f} (Okun e = 0.713)",
                  source="infinity_gem/calibration/wage_curve_calibration_20261111_ownv10.csv, row 'larger job loss (e + 2 s.e.)'", pc="low",
                  eng=lambda: {"wage_curve": _wc("larger job loss (e + 2 s.e.)")}),
    "wc_hi": dict(group="new row", choice="wage curve (beta)", tried=_wc_tried('smaller job loss (e - 2 s.e.)', "Okun e - 2 s.e."),
                  default=f"{D['beta']:.3f} (Okun e = 0.713)",
                  source="infinity_gem/calibration/wage_curve_calibration_20261111_ownv10.csv, row 'smaller job loss (e - 2 s.e.)'", pc="low",
                  eng=lambda: {"wage_curve": _wc("smaller job loss (e - 2 s.e.)")}),
    "wc_bo": dict(group="new row", choice="wage curve (beta)", tried=f"{BETA_BO:.3f} (pay elasticity -0.1)",
                  default=f"{D['beta']:.3f} (pay elasticity -0.41)",
                  source="Blanchflower and Oswald (1994), about -0.1 internationally, as cited by the calibration note; "
                         "beta = 0.1 x (1 - 0.039) / 0.039", pc="low", eng=lambda: {"wage_curve": BETA_BO}),
    "va_cd": dict(group="new row", choice="substitution among labour, capital and land (value added)",
                  tried="1.0 in every industry (Cobb-Douglas)", default="GTAP values by industry (0.20 to 1.68)",
                  source="PCGEM, Cororaton (2000): Cobb-Douglas value added (guide 08, section 3)", pc="low",
                  eng=lambda: {"elasticities": _va_uniform(1.0)}),
    "va_b23": dict(group="new row", choice="substitution among labour, capital and land (value added)",
                   tried="2.0 in every industry", default="GTAP values by industry (0.20 to 1.68)",
                   source="AMPLE-CGE, Briones et al. (2023), PIDS DP 2023-23: value added 2.0 (guide 08, section 3)", pc="low",
                   eng=lambda: {"elasticities": _va_uniform(2.0)}),
    "va72b": dict(group="new row", choice="substitution among labour, capital and land (value added)",
                  tried="the project's estimates: agriculture 0.29, construction 1.06", default="GTAP: agriculture 0.20-0.26, construction 1.40",
                  source="elasticity set 'ph_va72b' (research/elasticities_72bc; PSA ACMS/GVA/LFS, ASPBI 2015-2017)", pc="low",
                  eng=lambda: {"elasticities": elasticity_set("ph_va72b")}),
    "va72b_low": dict(group="new row", choice="substitution among labour, capital and land (value added)",
                      tried="the project's estimates, construction low: agriculture 0.29, construction 0.74",
                      default="GTAP: agriculture 0.20-0.26, construction 1.40",
                      source="elasticity set 'ph_va72b_low' (ASPBI with industry fixed effects, s.e. 0.22)", pc="low",
                      eng=lambda: {"elasticities": elasticity_set("ph_va72b_low")}),
    "dep_lo": dict(group="new row", choice="depreciation rate", tried="4.64%", default="5.02% (PWT 11.0 capital detail, 2023)",
                   source="PWT 11.0 main file delta, 2023 (guide 08, section 1)", pc="low", eng=lambda: {"depreciation": DEP_PWT_DELTA}),
    "dep_hi": dict(group="new row", choice="depreciation rate", tried="5.40%", default="5.02% (PWT 11.0 capital detail, 2023)",
                   source="IMF ICSD 2021 Manual, Table 1: private, middle income, 2016 (guide 08, section 1)", pc="low",
                   eng=lambda: {"depreciation": DEP_ICSD}),
    "ky_lo": dict(group="new row", choice="capital stock / GDP (rent-earning)", tried="1.69",
                  default="1.96 (PWT 11.0 2023, less IMF ICSD's public share)",
                  source="IMF ICSD, 2019: private + PPP capital (guide 08, section 1)", pc="low",
                  eng=lambda: {"capital_output": KY_ICSD_PRIVATE}),
    "ky_hi": dict(group="new row", choice="capital stock / GDP (rent-earning)", tried="2.42 (all capital, public included)",
                  default="1.96 (PWT 11.0 2023, less IMF ICSD's public share)",
                  source="PWT 11.0 capital detail, 2023: total capital / PSA GDP (guide 08, section 1); an upper bound", pc="low",
                  eng=lambda: {"capital_output": KY_PWT_TOTAL}),
    # ---- the two estimated values 0.4.3 added (alternatives on the Assumptions page) and the BSP's published rule ----
    "cet_off": dict(group="0.4.3 choice", choice="export response within the year (short-run CET)",
                    tried="off: the long-run CET in every year (textbook; as 0.4.1)", default="goods 0.535, services 0.045 (estimated)",
                    source="alternative on the Assumptions page (page section 2)", pc="low", eng=lambda: {"sr_cet": None}),
    "erpt_off": dict(group="0.4.3 choice", choice="peso pass-through into non-oil import prices within the year",
                     tried="full (1, textbook; as 0.4.1)", default=f"{D['erpt']:.3f} (estimated)",
                     source="range 0 to 1 (page section 2); sr_erpt None = full", pc="low", eng=lambda: {"sr_erpt": None},
                     peso=True),
    "bsp_annex3": dict(group="0.4.3 choice", choice="BSP rule coefficients", tried="PAMPh Annex 3 (0.70 / 2.50 / 0.50)",
                       default="'pamph' (chart-matched 0.721 / 2.05 / 0.10)",
                       source="BSP WPS 2020-12, Annex 3 (page section 3: 'reported as a sensitivity'; 0.4.3 definition)", pc="low",
                       eng=lambda: {"monetary": _rule("pamph_annex3", "lag")}),
    # ---- no sourced range: diagnostics, not for the page ----
    "ms0": dict(group="diagnostic", choice="margin slope on the output gap (s)", tried="0 (the option off: constant pass-through)",
                default=f"{D['s']:.3f} (fitted)", source="NO SOURCED RANGE: s is fitted, not estimated (dynamic.py notes); "
                "0 = the engine's default without P6", pc="low",
                eng=lambda: {"sr_markup_gap": 0.0, "sr_markup_floor": None, "sr_markup_ceiling": None}),
    "ms041": dict(group="diagnostic", choice="margin slope on the output gap (s)", tried="0.482 (0.4.0/0.4.1's fitted value, T15)",
                  default=f"{D['s']:.3f} (fitted)", source="NO SOURCED RANGE: the earlier fit (settings.OPTION_C_04)", pc="low",
                  eng=lambda: {"sr_markup_gap": float(settings.OPTION_C_04["sr_markup_gap"])}),
}
IFPRI_CASE = dict(group="0.4.1 row", choice="SAM", tried="IFPRI 2023 SAM (rice split), 0.4.3 values held", default="Infinity GEM SAM v1.1",
                  source="0.4.1 table's case; not a pure one-at-a-time change (see the note)", pc="low")
STAMP = time.strftime("%Y%m%d_%H%M")
TAG = ARGS.get("tag", "ifpri" if IFPRI else "w")
LOG = OUT / f"run_{STAMP}_{TAG}.log"


def log(s):
    line = f"{time.strftime('%H:%M:%S')} {s}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def _check_default_env():
    """The process must be on 0.4.3's own SAM (v1.1), shock (q3) and the default FIES base (2025)."""
    if settings.DEFAULT != SET or settings.sam_version(SET) != "1.1" or settings.pw_vintage(SET) != "q3":
        raise SystemExit(f"not 0.4.3: default {settings.DEFAULT!r}, SAM v{settings.sam_version(SET)}, works {settings.pw_vintage(SET)}")
    if _common.FIES_BASE != "fies2025":
        raise SystemExit(f"FIES base {_common.FIES_BASE!r}, not fies2025")
    if not IFPRI and CR.SAM_VARIANT != "own":
        raise SystemExit(f"scenario SAM {CR.SAM_VARIANT!r}, not 'own'")


def build(case):
    if case == "ifpri":
        kw = settings.option_c_kwargs(SET)
        beta = kw.pop("wage_curve")
        if kw.get("sr_cet") == settings.SR_CET_042C:      # resolved over IFPRI's commodities, as dynamic_kwargs does on Infinity GEM's own SAM
            from infinity_gem.sam import SAM
            kw["sr_cet"] = short_run_cet(SAM.load(paths.SAM_2023_RICE).accounts("c"), "level")
        R = CR.Runs("low", setting="0.3 recommended", wage_curve=beta, rule_reference="no-shock path", **kw)
        return R, kw
    c = CASES[case]
    kw = c["eng"]()
    return CR.Runs(c["pc"], setting=SET, **kw), kw


def _desc(kw):
    out = {}
    for k, v in kw.items():
        if k == "elasticities":
            sv = v["sigma_va"]
            out[k] = (f"sigma_va {min(sv.values()):.2f}-{max(sv.values()):.2f} over {len(sv)} activities"
                      f" (acons {sv.get('acons')}, arice {sv.get('arice')}); sigma_q {len(v['sigma_q'])} values")
        elif k == "monetary" and v is not None:
            r = v["rule"]
            out[k] = (f"rho {r['rho']:.3f}, phi_pi {r['phi_pi']:.3f}, phi_pi_lag {r.get('phi_pi_lag', '-')}, phi_x {r['phi_x']:.3f}, "
                      f"theta {v['theta']}")
        elif k == "sr_cet" and isinstance(v, dict):
            out[k] = f"{len(v)} commodities, {min(v.values()):.3f}-{max(v.values()):.3f}"
        elif k == "sr_labour_slack" and isinstance(v, dict):
            out[k] = ", ".join(f"{y}: {s:.4f}" for y, s in v.items())
        else:
            out[k] = repr(v)
    return out


def _engine_state(R):
    a = R.d.a
    mo = a.get("monetary")
    el = a.get("elasticities") or {}
    sv = el.get("sigma_va", {})
    return {"hoarding": a.get("hoarding"), "htm": (a.get("sr_consumption") or {}).get("htm"), "sr_oil_pass": a.get("sr_oil_pass"),
            "sr_markup_gap": a.get("sr_markup_gap"), "sr_markup_floor": a.get("sr_markup_floor"),
            "sr_markup_ceiling": a.get("sr_markup_ceiling"), "wage_curve": a.get("wage_curve"),
            "theta": None if mo is None else mo.get("theta"), "rule rho": None if mo is None else mo["rule"]["rho"],
            "rule phi_pi": None if mo is None else mo["rule"]["phi_pi"], "rule phi_x": None if mo is None else mo["rule"]["phi_x"],
            "sr_erpt": a.get("sr_erpt"), "sr_cet (min-max, n)": None if not a.get("sr_cet") else
            f"{min(a['sr_cet'].values()):.4f}-{max(a['sr_cet'].values()):.4f}, {len(a['sr_cet'])}",
            "depreciation": a.get("depreciation"), "capital_output": a.get("capital_output"),
            "short_run_unemployed": list(a.get("short_run_unemployed") or []), "les": "off (Cobb-Douglas)" if a.get("les") is None else "LES",
            "public_capital": a.get("public_capital"), "sigma_va acons": sv.get("acons"), "sigma_va arice": sv.get("arice"),
            "sigma_q cmric": (el.get("sigma_q") or {}).get("cmric"),
            "SAM": Path(str(getattr(getattr(R.d.ms, "sam", None), "source", "") or getattr(getattr(R.m, "sam", None), "source", ""))).name,
            "FIES base": R.ml.base, "public-works vintage": settings.pw_vintage(R.setting)}


def record(case, meta, kw, out, R, secs):
    row = {"case": case, "group": meta["group"], "choice": meta["choice"], "value tried": meta["tried"],
           "default value": meta["default"], "source of the value tried": meta["source"],
           "engine arguments": json.dumps(_desc(kw), default=str), **{k: out.get(k) for k in KEYS}}
    for k in KEYS:
        row[f"change vs default: {k}"] = (out[k] - REF[k]) if isinstance(out.get(k), float) and REF is not None else None
    for k in EXTRA:
        row[k] = out.get(k)
    if PESO_KEY in out:
        row[PESO_KEY] = out[PESO_KEY]
    row["seconds"] = round(secs)
    js = OUT / f"case_{case}.json"
    tmp = js.with_name(js.name + ".tmp")
    tmp.write_text(json.dumps({"row": row, "engine state": _engine_state(R), "headline": out,
                               "stamp": time.strftime("%Y-%m-%d %H:%M"), "log": LOG.name}, indent=1, default=str), encoding="utf-8")
    os.replace(tmp, js)
    log(f"  recorded {case}: GDP 2026 {out['GDP gap 2026 (%)']:.4f}, 2027 {out['GDP gap 2027 (%)']:.4f}; new poor "
        f"{out['new poor 2026 (M)']:.4f} / {out['new poor 2027 (M)']:.4f} M; inflation {out['inflation 2026, PSA weights (pp)']:.4f}; "
        f"rate {out['policy-rate gap 2026 (pp)']:.4f} ({secs:.0f} s)")


def run():
    _check_default_env()
    cases = ["ifpri"] if IFPRI else ARGS["cases"].split(",")
    bad = [c for c in cases if c != "ifpri" and c not in CASES]
    if bad:
        raise SystemExit(f"unknown case(s) {bad}")
    log(f"sensitivity_oat_043 {STAMP} tag {TAG}: setting {SET}, SAM variant {CR.SAM_VARIANT}, FIES {_common.FIES_BASE}, cases {cases}")
    for case in cases:
        t0 = time.time()
        log(f"--- {case}")
        if case in WC_CASES and not WC_FILE.exists():   # public version: see WC_CASES
            log(f"  NOT RUN {case}: needs {WC_NEEDS}")
            (OUT / f"case_{case}.not_run.txt").write_text(f"{time.strftime('%Y-%m-%d %H:%M')} NOT RUN: needs {WC_NEEDS}\n",
                                                          encoding="utf-8")
            continue
        R = None
        try:
            R, kw = build(case)
            log(f"  model and baseline: {time.time() - t0:.0f} s; engine {_desc(kw)}")
            out = CC.headline(R, lambda s: log(s))
            meta = IFPRI_CASE if case == "ifpri" else CASES[case]
            if meta.get("peso"):
                out.update(CC.peso_alone(R, lambda s: log(s)))
            if R.ml.base != "fies2025":
                raise RuntimeError(f"MicroLink base {R.ml.base!r}")
            record(case, meta, kw, out, R, time.time() - t0)
            if case == "default" and REF is not None:   # the reproduction check against the reference results, where present
                diffs = {k: out[k] - REF[k] for k in KEYS}
                worst = max(abs(v) for v in diffs.values())
                log(f"  REPRODUCTION vs checks/reference_043F_central.json: largest absolute difference {worst:.3e} "
                    f"({'PASS' if worst < 1e-6 else 'FAIL'}); " + ", ".join(f"{k} {v:+.2e}" for k, v in diffs.items()))
                if PESO_KEY in out:
                    log(f"  peso diagnostic {out[PESO_KEY]:.6f} vs reference {REF[PESO_KEY]:.6f}")
        except Exception as e:                       # noqa: BLE001  a case the engine refuses or that fails: logged, kept going
            import traceback
            log(f"  FAILED {case}: {e!r}")
            log(traceback.format_exc()[-1500:])
            (OUT / f"case_{case}.failed.txt").write_text(f"{time.strftime('%Y-%m-%d %H:%M')} {e!r}\n{traceback.format_exc()}",
                                                         encoding="utf-8")
        R = None
        gc.collect()
    log("done")


# --- collect -------------------------------------------------------------------------------------------------------------------
ORDER = ["default", "unemp_lm", "hoard0", "hoard099", "oil06", "oil10", "htm03", "htm06", "arm_gtap", "cobbd", "bspoff", "theta07",
         "theta2", "bsp_current", "pc_high", "pc_off", "ifpri", "wc_lo", "wc_hi", "wc_bo", "va_cd", "va_b23", "va72b", "va72b_low",
         "dep_lo", "dep_hi", "ky_lo", "ky_hi", "cet_off", "erpt_off", "bsp_annex3", "ms0", "ms041"]


def collect():
    import csv
    rows = []
    for c in ORDER:
        f = OUT / f"case_{c}.json"
        if f.exists():
            rows.append(json.loads(f.read_text(encoding="utf-8"))["row"])
    if not rows:
        raise SystemExit("no case files yet")
    fields = []
    for r in rows:
        fields += [k for k in r if k not in fields]
    csvp = OUT / "SENSITIVITY_one_at_a_time_0.4.3_25Nov2026.csv"
    with open(csvp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    f2 = lambda v, d=2: "" if v is None else (f"{v:+.{d}f}" if isinstance(v, float) else str(v))
    lines = ["| case | group | choice | value tried (default) | GDP 2026 | GDP 2027 | new poor 2026 | new poor 2027 | inflation 2026 | "
             "rate 2026 | PW multiplier | change: GDP 2026 / GDP 2027 / poor 2026 / poor 2027 / inflation / rate |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        ch = " / ".join(f2(r.get(f"change vs default: {k}")) for k in ("GDP gap 2026 (%)", "GDP gap 2027 (%)", "new poor 2026 (M)",
                                                                           "new poor 2027 (M)", "inflation 2026, PSA weights (pp)",
                                                                           "policy-rate gap 2026 (pp)"))
        lines.append(f"| {r['case']} | {r['group']} | {r['choice']} | {r['value tried']} ({r['default value']}) | "
                     f"{r['GDP gap 2026 (%)']:.2f}% | {r['GDP gap 2027 (%)']:.2f}% | {r['new poor 2026 (M)']:.2f} M | "
                     f"{r['new poor 2027 (M)']:.2f} M | {r['inflation 2026, PSA weights (pp)']:.2f} | {r['policy-rate gap 2026 (pp)']:.2f} | "
                     f"{r['public-works multiplier 2026']:.2f} | {ch} |")
    missing = [c for c in ORDER if not (OUT / f"case_{c}.json").exists()]
    mdp = OUT / "SENSITIVITY_table_0.4.3_25Nov2026.md"
    mdp.write_text("# Infinity GEM 0.4.3: one-at-a-time sensitivity, all cases (collected " + time.strftime("%d %b %Y, %H:%M") + ")\n\n"
                   "**NOT FOR CITATION.** Built by `sensitivity_oat_043.py collect` from the `case_*.json` files beside it. GDP = real GDP against "
                   "the no-shock path (a level, %); new poor = people below the poverty line against the no-shock path, FIES 2025 "
                   "base, millions (years cannot be added); inflation = the four shocks' effect on 2026 inflation, PSA weights (pp); "
                   "rate = the BSP rule's 2026 policy-rate gap (pp). A positive GDP change = a smaller loss.\n\n"
                   + "\n".join(lines) + "\n\n" + (f"Not (yet) run or failed: {', '.join(missing)}\n" if missing else "All cases ran.\n")
                   + ("" if WC_FILE.exists() else f"NOT RUN here: {', '.join(WC_CASES)} (they need {WC_NEEDS}).\n"),
                   encoding="utf-8")
    print(f"collected {len(rows)} cases -> {csvp.name}, {mdp.name}; missing {missing}")
    if not WC_FILE.exists():
        print(f"NOT RUN here: {', '.join(WC_CASES)} (they need {WC_NEEDS})")


def list_cases():
    for c, m in CASES.items():
        print(f"{c:12s} [{m['group']}] {m['choice']}: {m['tried']} (default {m['default']}); source: {m['source']}")
    print(f"{'ifpri':12s} [{IFPRI_CASE['group']}] {IFPRI_CASE['choice']}: {IFPRI_CASE['tried']}")
    print(f"default values: {D}; beta_BO {BETA_BO:.6f}")
    sv = _va_uniform(1.0)["sigma_va"]
    print(f"uniform VA covers {len(sv)} activities; SAM v{settings.sam_version(SET)} has {len(_activities())}; 'ph' has "
          f"{len(elasticity_set('ph')['sigma_va'])}; missing from 'ph': {sorted(set(_activities()) - set(elasticity_set('ph')['sigma_va']))}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    {"run": run, "collect": collect, "list": list_cases}[MODE]()
