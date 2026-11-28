"""Checks BM1, WL1, HG1 (0.4.3, 25 Nov 2026): the three
standard numerical tests of an applied CGE model, run on the DEFAULT model a user gets (setting "0.4.3 recommended": Infinity GEM SAM v1.1,
static CGE with the "0.3 recommended" arguments, the dynamic hybrid with option (c) and the BSP rule) and, statically, on Infinity GEM SAM v1.0
(the SAM every frozen reference of the suite uses). C1-C5, C8 and S2 already run these tests on IFPRI's 2023 and 2018 SAMs and on the
"0.3 recommended" petroleum-split SAM; Y1/S2/S13 run the dynamic zero shock on the 0.2 and 0.3 engines; the option checks (ACC1, MG1,
ER1, OP1, SL1, EC1, CS1) test the baseline YEAR at a higher price level. Nothing before this file tested them on SAM v1.1, on the 0.4.3
dynamic engine, on every SAM account after a shock, or on the whole dynamic path. Design note: a design note (not included).

The suite pins INFINITY_GEM_SAM_VERSION=1.0 (and INFINITY_GEM_PW_VINTAGE, INFINITY_GEM_FIES_BASE) for every other check; this file REMOVES the SAM and vintage pins
in its own process, so "the default" is what a user gets (v1.1), and names v1.0 explicitly where it tests it. No microsimulation is used.

Static models (each SAM): long run (investment closure), savings closure, short run (settings.short_run_closure("0.4.3 recommended"):
Keynesian, all three skills on fixed peso wages, fixed capital; land fixed, as the 2026 scenarios' short run).
Shock A (every effect the rebuilt SAM can show): world oil +30% (infinity_gem.oil.cge_oil_shock), world rice price +20%, construction
investment -10%. Shock B (transfers): remittances -10%, foreign saving -20%, government transfers +10%.
Dynamic model: settings.dynamic_kwargs("0.4.3 recommended", public_capital="low", rice=True, land="fixed"), general_stock False,
short_run_years (2025, 2026, 2027), as scenarios/combined_revised.Runs builds it (the 2026 scenarios' engine; the rule's reference here is the
baseline, not the no-shock path with the policies, because no policy is in these paths). Dynamic shock: 2026 oil +30% and construction
-10%; 2027 oil +15% and the peso 2% weaker; 2028 (a long-run year) oil +10%.

BM (benchmark replication):
  BM1.S1  SAM v1.1, three closures: every equation's residual at the benchmark point < 1e-9; the solve returns the benchmark point
          (max |x - x0| < 1e-9); every benchmark price is its base value 1 (PQ, PDS, PX, PA, PE, PVA, WF, EXR, CPI, PTRC; 1e-9); the SAM
          rebuilt from the solution equals the SAM (max cell gap < 1e-6 ₱ bn); GDP by expenditure and by income equal the SAM's own GDP
          computed here from the table's cells (relative 1e-10);
  BM1.S2  the same on SAM v1.0;
  BM1.D1  dynamic, 0.4.3 default: the baseline hits the growth path (< 1e-6 pp); a zero shock in the three short-run years (every
          option (c) key and the BSP rule on) reproduces the baseline in every year (real GDP, CPI, peso, real consumption and investment,
          and the year's QA, QH, QE, QM, QINV, EMP, PQ, WF; relative 1e-9), also with the rule acting in every year 2025-2030, and the
          rule's rate gap is 0 in every year.
WL (Walras's law and accounting closure after a shock):
  WL1.S1  SAM v1.1, three closures, shock A: solved; the Walras slack (the omitted market: saving = investment) < 1e-9 of investment;
          saving less investment recomputed here from the solution's incomes (households, firms, government, foreign saving x peso)
          < 1e-9 of investment; the current account in US$ closes (1e-9 of imports); GDP by expenditure = by income (relative 1e-9);
          the SAM rebuilt from the solution balances in EVERY account, s-i and row included (row total = column total, 1e-9 of the
          SAM's total; foreign saving booked at its solved value: cge.rebuild_sam books it at the benchmark, which the Keynesian
          closure moves); tamper: one rebuilt cell raised by ₱0.01 bn is caught;
  WL1.S2  SAM v1.1, three closures, shock B: solved; Walras slack, saving = investment by hand, current account, GDP identity (the
          rebuilt SAM is not used: rebuild_sam books transfers at their benchmark values);
  WL1.S3  SAM v1.0, three closures, shock A: as WL1.S1;
  WL1.D1  dynamic, 0.4.3 default, shocked path with the BSP rule: the rule converged; in every year the Walras slack, saving =
          investment by hand, the current account and the GDP identity (as WL1.S1, 1e-9 / 1e-8 relative).
HG (price homogeneity: the numeraire x 1.1):
  HG1.S1  SAM v1.1, three closures, at the benchmark and under shock A: the scaled model's residuals at the scaled solution (every
          price, wage, rent and nominal anchor x 1.1) < 1e-9 (the algebra), and a solve from the cold start gives every quantity
          unchanged, every price x 1.1 and every nominal income, tax and saving x 1.1 (relative 1e-9), and the rebuilt SAM x 1.1 cell by
          cell; nominal anchors: the CPI in the long-run closures; the peso and the fixed peso wages in the short run; tamper: the short
          run with the peso x 1.1 but the peso wages NOT scaled moves real output (> 1e-4: fixed nominal wages are real rigidities);
  HG1.S2  the same on SAM v1.0;
  HG1.D1  dynamic, 0.4.3 default with the BSP rule OFF: the baseline re-run with the CPI numeraire x 1.1 in every year = the baseline
          with every price x 1.1 and every quantity unchanged (1e-9); the shocked path on that baseline (its short-run anchors then x 1.1
          from the baseline) = the shocked path with every quantity unchanged and every price and nominal value x 1.1 in every year (1e-8);
  HG1.D2  the same with the BSP rule ON. A policy rule that targets a price LEVEL or a nominal rate of inflation fixes the price level
          and so breaks homogeneity by design; Infinity GEM's rule reads its gaps against the baseline (the scenario's CPI and peso over the
          baseline's, monetary_gaps), so scaling the baseline's price path with the scenario's leaves its gaps, its rate path and every
          real result unchanged: this test checks that (rate path 1e-8, quantities and prices 1e-7, the rule's own tolerance 0.01 pp
          being far looser).
Run: py -I -X utf8 checks/test_standard_cge.py [--only BM|WL|HG] [--static]   (static parts: about a minute; each dynamic part several
minutes; the suite runs --only BM, --only WL and --only HG as checks BM1, WL1, HG1)
Public repository: needs only Infinity GEM SAM v1.0/v1.1 and the files the dynamic default already reads (documented baseline, LFS slack, BSP
rule coefficients); no licensed FIES-LFS file and no microsimulation.
"""
import os
import sys
import time
from pathlib import Path

for _k in ("INFINITY_GEM_SAM_VERSION", "INFINITY_GEM_PW_VINTAGE", "INFINITY_GEM_SETTING"):
    os.environ.pop(_k, None)                                       # NOT pinned: the default (Infinity GEM SAM v1.1), as R43 does
os.environ["INFINITY_GEM_FIES_BASE"] = "fies2023"                          # not used here (no microsimulation); pinned as every check
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import warnings                                                   # noqa: E402
warnings.filterwarnings("ignore")
import numpy as np                                                # noqa: E402

from infinity_gem import paths                                        # noqa: E402
from infinity_gem import settings as ST                               # noqa: E402
from infinity_gem.cge import CGE                                      # noqa: E402
from infinity_gem.oil import cge_oil_shock                            # noqa: E402

SETTING = "0.4.3 recommended"
LAM = 1.1                                                          # the numeraire's scale in HG
SR_YEARS = (2025, 2026, 2027)                                      # scenarios/combined_revised.SHORT
RATE = "policy_rate_gap_pp"                                        # DynamicCGE.monetary_scenario's table: the rule's rate gap
QKEYS = ("QA", "QX", "QE", "QD", "QM", "QQ", "QF", "QVA", "QINT", "QH", "QHA", "QG", "QINV", "EMP", "QFH", "T", "FSAV", "IADJ",
         "MPSADJ", "pwm", "pwe", "fcu_out", "fcu_in")              # real quantities, US$ values and dimensionless closure variables
PKEYS = ("PA", "PX", "PDS", "PE", "PM", "PQ", "PVA", "WF", "W", "EXR", "CPI", "PTRC", "UNITREV")
NKEYS = ("YF", "YIF", "YE", "YH", "DY", "EH", "HSAV", "ESAV", "YG", "GEXP", "GSAV", "MTAX", "STAX", "ATAX")
BASE_ONE = ("PQ", "PDS", "PX", "PA", "PE", "PVA", "WF", "EXR", "CPI", "PTRC")
RESULTS = []


def report(name, ok, msg):
    RESULTS.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {msg}", flush=True)


def rd(a_, b_):
    """Largest relative difference; entries that are zero in both count 0; a scale floor of 1e-12 for entries near zero."""
    a_, b_ = np.atleast_1d(np.asarray(a_, float)), np.atleast_1d(np.asarray(b_, float))
    if a_.shape != b_.shape:
        return float("inf")
    r = np.abs(a_ - b_) / np.maximum(np.maximum(np.abs(a_), np.abs(b_)), 1e-12)
    r[(a_ == 0) & (b_ == 0)] = 0.0
    return float(r.max()) if np.all(np.isfinite(r)) else float("inf")


def merge(*specs):
    out = {}
    for s in specs:
        for k, v in s.items():
            out[k] = {**out[k], **v} if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


# ----------------------------------------------------------------------------------------------------------------------- static
def static_models(version):
    kw = ST.cge_kwargs(SETTING, rice=True)
    kw.pop("path")
    p = paths.sam_own(version)
    sr = dict(ST.short_run_closure(SETTING), land="fixed")
    return p, {"long run": CGE.from_sam(p, **kw),
               "savings": CGE.from_sam(p, **kw, closure="savings"),
               "short run": CGE.from_sam(p, **kw, **sr)}


def shock_a(m):
    return merge(cge_oil_shock(m, 0.30), {"pwm_scale": {"cmric": 1.2}}, {"qinv_scale": {"ccons": 0.9}})


SHOCK_B = {"remit_scale": 0.9, "fsav_scale": 0.8, "trg_scale": 1.1}


def sam_gdp(m):
    """GDP of the SAM itself, from its cells (not from the model): expenditure = households' + government's purchases + investment
    and stock change + exports less imports; income = factor payments by activities + taxes on products (and activity taxes)."""
    T, A, C, F, H = m.sam.table, m.A, m.C, m.F, m.H
    exp_ = (T.loc[C, H].values.sum() + T.loc[C, "gov"].sum() + T.loc[C, "s-i"].sum() + T.loc[C, "dstk"].sum()
            + T.loc[C, "row"].sum() - T.loc["row", C].sum())
    inc = T.loc[F, A].values.sum() + T.loc["mtax", C].sum() + T.loc["stax", C].sum()
    if "atax" in T.index:
        inc += T.loc["atax", A].sum()
    return float(exp_), float(inc)


def rebuilt(m, s):
    """cge.rebuild_sam with foreign saving at its solved value (rebuild_sam books self.fsav x EXR, the benchmark's)."""
    S = m.rebuild_sam(s)
    S.loc["s-i", "row"] = float(s["FSAV"]) * float(s["EXR"]) + float(s.v.get("GFOR", 0.0)) * float(s["EXR"])
    return S


def accounts(m, s):
    """(Walras slack / investment, saving - investment by hand / investment, current account / imports, GDP gap relative)."""
    v = s.v
    inv = float(np.asarray(v["PQ"], float) @ (np.asarray(v["QINV"], float) + m.qdst))
    sav = (float(np.sum(v["HSAV"])) + float(v["ESAV"]) + float(v["GSAV"])
           + (float(v["FSAV"]) + float(v.get("GFOR", 0.0))) * float(v["EXR"]))
    g = m.gdp(s)
    return (abs(float(v["WALRAS"])) / float(m.qinv.sum()), abs(sav - inv) / inv,
            abs(float(v["fcu_out"]) - float(v["fcu_in"])) / float(m.QM0.sum()),
            abs(g["nominal_expenditure"] - g["nominal_income"]) / abs(g["nominal_expenditure"]))


def imbalance(S):
    return float((S.sum(axis=1) - S.sum(axis=0)).abs().max()) / float(S.values.sum())


def bm_static(label, version):
    p, ms = static_models(version)
    out, ok = [], True
    for k, m in ms.items():
        x0 = m.x0()
        r0 = float(np.abs(m.evaluate(x0, m.make_shocks())[0]).max())
        b = m.solve()
        dx = float(np.abs(b.x - x0).max())
        dp = max(float(np.abs(np.atleast_1d(np.asarray(b[q], float)) - 1.0).max()) for q in BASE_ONE)
        gap = float((m.rebuild_sam(b) - m.sam.table).abs().values.max())
        ge, gi = sam_gdp(m)
        g = m.gdp(b)
        dg = max(abs(g["nominal_expenditure"] - ge), abs(g["nominal_income"] - gi), abs(ge - gi)) / ge
        good = b.ok and r0 < 1e-9 and dx < 1e-9 and dp < 1e-9 and gap < 1e-6 and dg < 1e-10
        ok &= good
        out.append(f"{k}: residual {r0:.1e}, |x-x0| {dx:.1e}, prices-1 {dp:.1e}, SAM gap {gap:.1e}, GDP vs the SAM's {dg:.1e}")
    report(f"BM1.{label} benchmark replication, Infinity GEM SAM v{version} ({p.name}; GDP ₱{ge:,.1f} bn)", ok, "; ".join(out))


def wl_static(label, version, which):
    p, ms = static_models(version)
    out, ok = [], True
    for k, m in ms.items():
        s = m.solve(shock_a(m) if which == "A" else SHOCK_B)
        w, si, ca, gd = accounts(m, s)
        good = s.ok and w < 1e-9 and si < 1e-9 and ca < 1e-9 and gd < 1e-9
        msg = f"{k}: solved {s.ok}, Walras {w:.1e}, S-I by hand {si:.1e}, current account {ca:.1e}, GDP identity {gd:.1e}"
        if which == "A":
            S = rebuilt(m, s)
            imb = imbalance(S)
            S2 = S.copy()
            S2.iloc[0, 1] += 0.01
            caught = imbalance(S2) > 1e-9
            raw = imbalance(m.rebuild_sam(s))
            good = good and imb < 1e-9 and caught
            msg += f", every SAM account {imb:.1e} (rebuild_sam's benchmark foreign saving: {raw:.1e}), tamper caught {caught}"
        ok &= good
        out.append(msg)
    report(f"WL1.{label} Walras and accounts after shock {which}, Infinity GEM SAM v{version}", ok, "; ".join(out))


def scaled_x(m, x, lam):
    """The unknowns at every price, wage and rent x lam (the peso too, unless it is the fixed numeraire whose slot holds foreign saving)."""
    y = x.copy()
    keys = ["PDS", "PQ", "WF", "RK", "RL", "RN", "WALRAS"]
    if not (m.closure == "keynesian" and m.fx == "fixed"):
        keys.append("EXR")
    for k in keys:
        y[m.slices[k]] *= lam
    return y


def anchors(m, lam, spec=None):
    sp = dict(spec or {})
    if m.closure == "keynesian":
        sp["exr"] = lam * float(sp.get("exr", 1.0))
        sp["wbar"] = {f: lam for f in m.unemployed} if m.wage != "real" else {}
    else:
        sp["cpi"] = lam
    return sp


def masks(m, s0, labour_only=False):
    """The entries of a price vector that are prices of something: cge.py keeps a placeholder 1 for a commodity with no home supply
    (PDS outside iD), a commodity no activity makes (PX where QX is 0), a factor price that is not a market price (WF of fixed capital,
    fixed land; their rents are in W) and W where an activity uses none of a factor. Those placeholders are constants, not prices, and
    are left out of the comparison. labour_only (dynamic paths): WF of the labour types only, because land is mobile in the long-run
    years' model and fixed (WF a placeholder, rents in W) in the short-run years' model."""
    lab = [k for k, f in enumerate(m.F) if f.startswith("flab")]
    wf = lab if labour_only else sorted(set(m.iFM) | set(m.iU) | set(lab))
    return {"PDS": np.asarray(m.iD, int), "PQ": np.asarray(m.iQ, int), "PX": np.asarray(s0["QX"], float) > 0,
            "WF": np.asarray(wf, int), "W": np.asarray(m.QF0, float) > 0}


def pick(v, mk):
    a = np.asarray(v, float)
    return a if mk is None else a[mk]


def compare_scaled(s1, s0, lam, m, labour_only=False):
    """(quantities, prices / lam, nominal values / lam): largest relative differences; MPSADJ (a saving-rate adjustment near 0 at the
    benchmark) by absolute difference. Returns the worst key of each group too. lam 1: the two solutions are compared as they are."""
    mk = masks(m, s0, labour_only)
    q = {k: rd(s1[k], s0[k]) for k in QKEYS if k in s0.v and k not in ("MPSADJ", "QFH")}
    q["MPSADJ (abs)"] = abs(float(s1["MPSADJ"]) - float(s0["MPSADJ"]))
    if "QFH" in s0.v:                            # hoarded labour: 0 in the long-run model, ~1e-20 at a zero shock in the short run's
        q["QFH (of employment)"] = (float(np.abs(np.asarray(s1["QFH"], float) - np.asarray(s0["QFH"], float)).max())
                                    / float(np.abs(np.asarray(s0["EMP"], float)).max()))
    p = {k: rd(pick(s1[k], mk.get(k)) / lam, pick(s0[k], mk.get(k))) for k in PKEYS if k in s0.v}
    n = {k: rd(np.asarray(s1[k], float) / lam, s0[k]) for k in NKEYS if k in s0.v}
    worst = lambda d_: max(d_.items(), key=lambda kv: kv[1])
    return worst(q), worst(p), worst(n)


def hg_static(label, version):
    p, ms = static_models(version)
    out, ok = [], True
    for k, m in ms.items():
        for nm, sh in (("benchmark", {}), ("shock A", shock_a(m))):
            s0 = m.solve(sh)
            sp = anchors(m, LAM, sh)
            ra = float(np.abs(m.evaluate(scaled_x(m, s0.x, LAM), m.make_shocks(sp))[0]).max())
            s1 = m.solve(sp)
            (kq, hq), (kp, hp), (kn, hn) = compare_scaled(s1, s0, LAM, m)
            hs = rd(m.rebuild_sam(s1).values / LAM, m.rebuild_sam(s0).values)
            good = s0.ok and s1.ok and ra < 1e-9 and max(hq, hp, hn, hs) < 1e-9
            ok &= good
            out.append(f"{k}, {nm}: residual at the scaled point {ra:.1e}; cold solve (ok {s1.ok}): quantities {hq:.1e} ({kq}), "
                       f"prices/1.1 {hp:.1e} ({kp}), nominal/1.1 {hn:.1e} ({kn}), SAM/1.1 {hs:.1e}")
    m = ms["short run"]
    st = m.solve({"exr": LAM})                                       # tamper: the peso x 1.1, the peso wages left at their level
    tq = rd(st["QA"], m.solve()["QA"])
    caught = st.ok and tq > 1e-4
    ok &= caught
    out.append(f"tamper (short run, peso x 1.1, wages not scaled): real output moves {tq:.1e} (caught {caught})")
    report(f"HG1.{label} price homogeneity (numeraire x {LAM}), Infinity GEM SAM v{version}", ok, "; ".join(out))


# ---------------------------------------------------------------------------------------------------------------------- dynamic
_D = {}


def dyn():
    if "d" not in _D:
        from infinity_gem.dynamic import DynamicCGE
        t0 = time.time()
        kw = ST.dynamic_kwargs(SETTING, public_capital="low", rice=True, land="fixed")
        kw["public_capital"] = dict(kw["public_capital"], general_stock=False)
        kw["short_run_years"] = SR_YEARS
        d = DynamicCGE(**kw)
        d.baseline()
        _D["d"] = d
        print(f"  (dynamic {SETTING} model on Infinity GEM SAM v{ST.sam_version(SETTING)}, baseline in {time.time() - t0:.0f} s; "
              f"BSP rule {'on' if d.a['monetary'] else 'off'})", flush=True)
    return _D["d"]


def dyn_shock(d):
    return {2026: merge(cge_oil_shock(d.m, 0.30), {"qinv_scale": {"ccons": 0.9}}),
            2027: merge(cge_oil_shock(d.m, 0.15), {"exr_scale": 1.02}),
            2028: cge_oil_shock(d.m, 0.10)}


def path_gap(p, q, years, m):
    """A path against another, every year: the table's columns, and every quantity, price and nominal value of each year's solution
    (compare_scaled at lam 1; WF of labour only, the placeholders left out: masks())."""
    tab = max(rd(p.table[c].values, q.table[c].values) for c in ("real_gdp", "cpi", "exr", "real_consumption", "real_investment"))
    sol, worst = 0.0, ""
    for t in years:
        for kv in compare_scaled(p.solutions[t], q.solutions[t], 1.0, m, labour_only=True):
            if kv[1] > sol:
                sol, worst = kv[1], f"{kv[0]} {t}"
    return tab, sol, worst


def bm_dynamic():
    d = dyn()
    b = d.base
    miss = float(np.abs(b.table["real_gdp_growth_pct"].values[1:] - np.array([d.growth[t] for t in d.years[1:]])).max())
    z = {t: {} for t in SR_YEARS}
    p1 = d.scenario(z)
    t1, s1, w1 = path_gap(p1, b, d.years, d.m)
    p2 = d.monetary_scenario(z, years=[t for t in d.years if t >= 2025], **d.a["monetary"])
    t2, s2, w2 = path_gap(p2, b, d.years, d.m)
    r1 = float(np.abs(p1.monetary[RATE]).max()) if p1.monetary is not None else float("nan")
    r2 = float(np.abs(p2.monetary[RATE]).max()) if p2.monetary is not None else float("nan")
    short = list(p1.table.index[p1.table["closure"] == "short run"]) if "closure" in p1.table else []
    ok = miss < 1e-6 and max(t1, s1, t2, s2) < 1e-9 and r1 < 1e-9 and r2 < 1e-9 and short == list(SR_YEARS)
    report("BM1.D1 dynamic 0.4.3 default: baseline on the growth path; zero shock (option (c) and the BSP rule on) = baseline", ok,
           f"growth miss {miss:.1e} pp; zero shock in {short} (short-run years): table {t1:.1e}, solutions {s1:.1e} ({w1}), rate gap "
           f"max {r1:.1e} pp; rule acting 2025-2030: table {t2:.1e}, solutions {s2:.1e} ({w2}), rate gap max {r2:.1e} pp")


def wl_dynamic():
    d = dyn()
    p = d.scenario(dyn_shock(d))
    conv = bool(p.monetary.attrs.get("converged", False)) if p.monetary is not None else False
    rows, worst = [], [0.0, 0.0, 0.0, 0.0]
    for t in d.years:
        a = accounts(d.m, p.solutions[t])         # qdst, qinv and QM0 are the SAM's (the short-run model's are the same)
        worst = [max(x, y) for x, y in zip(worst, a)]
    ok = conv and worst[0] < 1e-9 and worst[1] < 1e-9 and worst[2] < 1e-9 and worst[3] < 1e-8
    gdp26 = (p.table.loc[2026, "real_gdp"] / d.base.table.loc[2026, "real_gdp"] - 1) * 100
    report("WL1.D1 dynamic 0.4.3 default, shocked path with the BSP rule: accounts close in every year", ok,
           f"rule converged {conv}; worst over {d.years[0]}-{d.years[-1]}: Walras {worst[0]:.1e}, S-I by hand {worst[1]:.1e}, "
           f"current account {worst[2]:.1e}, GDP identity {worst[3]:.1e}; (real GDP 2026 {gdp26:+.3f}% against the baseline)")


def scaled_path(d, fn):
    """Run fn() with the long-run model's CPI numeraire x LAM in every solve (a test-side wrapper on this instance only)."""
    orig = d.m.solve

    def solve_scaled(spec=None, x_start=None, tol=1e-10, verbose=False):
        sp = dict(spec or {})
        sp.setdefault("cpi", LAM)
        if x_start is None:
            x_start = scaled_x(d.m, d.m.x0(), LAM)
        return orig(sp, x_start=x_start, tol=tol, verbose=verbose)
    d.m.solve = solve_scaled
    try:
        return fn()
    finally:
        del d.m.solve


def path_scaled_gap(ps, p, years, m):
    """compare_scaled year by year (the placeholders of masks() on the long-run model m: same SAM, labour always compared), and the
    path's table (real columns equal, nominal columns / LAM)."""
    hq = hp = 0.0
    for t in years:
        (_, q), (_, pr), (_, n) = compare_scaled(ps.solutions[t], p.solutions[t], LAM, m, labour_only=True)
        hq, hp = max(hq, q), max(hp, pr, n)
    ht = max(max(rd(ps.table[c].values, p.table[c].values) for c in ("real_gdp", "real_consumption", "real_investment")),
             max(rd(ps.table[c].values / LAM, p.table[c].values) for c in ("nominal_gdp", "cpi", "exr")))
    return hq, hp, ht


def hg_dynamic(rule_on):
    d = dyn()
    mo = d.a["monetary"]
    base = d.base
    sh = dyn_shock(d)
    try:
        d.a["monetary"] = mo if rule_on else None
        p = d.scenario(sh)
        bs = scaled_path(d, lambda: d._run(tfp_path=base.tfp))            # the baseline at the numeraire x 1.1 in every year
        bq, bp, bt = path_scaled_gap(bs, base, d.years, d.m)
        d.base = bs
        ps = scaled_path(d, lambda: d.scenario(sh))
    finally:
        d.base = base
        d.a["monetary"] = mo
    hq, hp, ht = path_scaled_gap(ps, p, d.years, d.m)
    if rule_on:
        hr = rd(ps.monetary[RATE].values, p.monetary[RATE].values)
        conv = bool(ps.monetary.attrs.get("converged")) and bool(p.monetary.attrs.get("converged"))
        it = (p.monetary.attrs.get("iterations"), ps.monetary.attrs.get("iterations"))
        rmax = float(np.abs(p.monetary[RATE]).max())
        ok = conv and max(bq, bp, bt) < 1e-9 and hr < 1e-8 and max(hq, hp, ht) < 1e-7
        extra = f"; rule converged {conv} (iterations {it[0]}, {it[1]}), rate path {hr:.1e} (largest gap {rmax:.3f} pp)"
        name = "HG1.D2 dynamic homogeneity, BSP rule ON (its gaps are read against the baseline, so scaling both leaves them)"
    else:
        ok = max(bq, bp, bt) < 1e-9 and max(hq, hp, ht) < 1e-8
        extra = ""
        name = "HG1.D1 dynamic homogeneity, BSP rule OFF: the whole path at the numeraire x 1.1"
    report(name, ok, f"baseline: quantities {bq:.1e}, prices and nominal /1.1 {bp:.1e}, table {bt:.1e}; shocked path: quantities "
                     f"{hq:.1e}, prices and nominal /1.1 {hp:.1e}, table {ht:.1e}{extra}")


def main():
    only = sys.argv[sys.argv.index("--only") + 1].upper() if "--only" in sys.argv else "ALL"
    static_only = "--static" in sys.argv
    t0 = time.time()
    if only in ("BM", "ALL"):
        bm_static("S1", "1.1")
        bm_static("S2", "1.0")
        if not static_only:
            bm_dynamic()
    if only in ("WL", "ALL"):
        wl_static("S1", "1.1", "A")
        wl_static("S2", "1.1", "B")
        wl_static("S3", "1.0", "A")
        if not static_only:
            wl_dynamic()
    if only in ("HG", "ALL"):
        hg_static("S1", "1.1")
        hg_static("S2", "1.0")
        if not static_only:
            hg_dynamic(False)
            hg_dynamic(True)
    print(f"{sum(RESULTS)}/{len(RESULTS)} pass ({time.time() - t0:.0f} s)")
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
