"""Check RX1 (0.4.6, Thu 3 Dec 2026; a FIX, on by default): re-exports net to
zero in the current account under every shock (cge.py rex_pricing='transit'; the old booking by name, rex_pricing='legacy' or
the environment variable INFINITY_GEM_REX_PRICING=legacy).

The bug (found by a solver stress test, 2 Dec 2026): re-exports (CGE.rex, recorded exports above domestic output,
'cmach') were bought at pwm and sold at pwe. When a shock moved the two world prices of that good apart, the margin
EXR x sum((pwe - pwm) x rex) entered the current account but no domestic income or saving account, so savings = investment
held only through a non-zero Walras slack (up to 5.6% of investment in the stress test). Re-exports carry no tariff, margin or
domestic value added, so no resident earns anything on them: the fix books them at one price, the world price paid (pwm_x),
on both sides. IFPRI's model on the netted SAM (the 18 Nov 2026 full-size GAMS benchmark) carries no re-exports at all.

Tests (each prints [PASS] or [FAIL]; exit 0 only if all pass):
  T1 the setting: the default is 'transit'; INFINITY_GEM_REX_PRICING=legacy gives 'legacy'; the keyword wins over the variable; an
     unknown value is refused.
  T2 THE REGRESSION: divergent pwm and pwe of the re-exported good (cmach) in three models (core IFPRI-style model on IFPRI's
     2023 SAM, investment closure; the same on Infinity GEM SAM v1.1, savings closure; the default short run on Infinity GEM SAM v1.1:
     Keynesian closure, markup pricing, the 0.4.3 gap rule): the Walras slack is 0 to 1e-9 of investment, GDP by expenditure
     = GDP by income (1e-8 of GDP), and every account of the rebuilt SAM balances (1e-8 of its total; in the short run the
     row and s-i accounts are left out: rebuild_sam books foreign saving at its benchmark there, not the Keynesian closure's
     FSAVS, so they differ under ANY shock: a separate reporting issue, CHANGELOG.md, known issues).
  T3 the old booking is reachable and was the bug: under 'legacy' the same runs equal the pre-change engine (cge.py as it was,
     frozen in checks/reference_cge_pre_rex_046.py = version 0.4.5's cge.py, SHA-256 below) to the bit, and their Walras slack
     equals EXR x sum((pwm - pwe) x rex) (1e-9 of investment).
  T4 nothing else moves: with pwm and pwe of the re-exported good equal (left at base, or moved together), 'transit' equals the
     pre-change engine to the bit: oil +30%, tariffs x0.5, investment -10%, cmach pwm and pwe both x1.1, and a peso
     depreciation with incomplete pass-through (erpt; re-exports keep the world price) in the short run.
  T5 transit = no re-exports at all: under divergent cmach prices the model equals the same model calibrated on the SAM with the
     re-exports netted off both exports and imports (as IFPRI's GAMS data on 18 Nov 2026) in every real variable and price (1e-8).

Run:  py -I -B -X utf8 checks/test_rex_transit.py        (about 1-3 minutes)
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
os.environ.pop("INFINITY_GEM_REX_PRICING", None)                           # the default under test, whatever the caller's environment
import numpy as np                                                  # noqa: E402

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
PRE = HERE / "reference_cge_pre_rex_046.py"
# public version: the SHA-256 of this repository's copy (its comments reworded, its code unchanged; the development
# copy's file: 13d904be6f0f62ec562c00b9e9a4aa933668c90db66558ec16ed00bc2abecf05)
PRE_SHA = "cd3999dae429ff68e33fad3265baefac066e2103bbe029d1d722b54449ef6b2c"   # infinity_gem/cge.py before the fix (= version 0.4.5's)

from infinity_gem import paths                                          # noqa: E402
from infinity_gem.cge import CGE                                        # noqa: E402
from infinity_gem.sam import SAM                                        # noqa: E402
from infinity_gem.settings import OPTION_C_043, cge_kwargs, short_run_closure   # noqa: E402

results = []
REAL = ("QA", "QX", "QD", "QE", "QM", "QQ", "QH", "QG", "QINV", "QF", "QVA", "QINT", "PA", "PX", "PDS", "PE", "PM", "PQ", "PVA",
        "W", "WF", "EXR", "CPI", "YH", "YG", "GSAV", "HSAV", "ESAV", "MPSADJ", "IADJ")


def report(name, ok, detail):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def pre_engine():
    if hashlib.sha256(PRE.read_bytes()).hexdigest() != PRE_SHA:
        raise SystemExit(f"{PRE.name}: SHA-256 differs from the frozen pre-change file")
    name = "infinity_gem._cge_pre_rex_046"
    if name in sys.modules:
        return sys.modules[name]
    src = PRE.read_bytes().decode("utf-8")
    if "rex_pricing" in src:
        raise SystemExit("the frozen file already has rex_pricing: it is not the pre-change engine")
    spec = importlib.util.spec_from_loader(name, loader=None, origin=str(PRE))
    mod = importlib.util.module_from_spec(spec)
    mod.__file__, mod.__package__ = str(PRE), "infinity_gem"
    sys.modules[name] = mod
    exec(compile(src, str(PRE), "exec"), mod.__dict__)
    return mod


def maxdiff(a, b, keys=None):
    keys = keys or sorted(set(a.v) & set(b.v))
    m = 0.0
    for k in keys:
        if k not in a.v or k not in b.v:
            continue
        x, y = a.v[k], b.v[k]
        if x is None or y is None or isinstance(x, (str, dict)):
            continue
        x, y = np.asarray(x, float), np.asarray(y, float)
        if x.shape != y.shape:
            return np.inf
        if x.size:
            m = max(m, float(np.max(np.abs(x - y))))
    return m


# ---- the three models (as the solver stress test of 2 Dec 2026 builds them)
def _core_ifpri(M, sam=None, **kw):
    return (M(sam, closure="investment", margins="split", **kw) if sam is not None
            else M.from_sam(paths.SAM_2023, closure="investment", margins="split", **kw)), {}


def _core_own(M, sam=None, **kw):
    return (M(sam, closure="savings", margins="split", **kw) if sam is not None
            else M.from_sam(paths.sam_own("1.1"), closure="savings", margins="split", **kw)), {}


def _short_run(M, sam=None, **kw):
    k = cge_kwargs("0.4.3 recommended", rice=True)
    path = k.pop("path")
    args = dict(**short_run_closure("0.4.3 recommended"), land="fixed", **k, pricing="markup", **kw)
    m = M(sam, **args) if sam is not None else M.from_sam(path, **args)
    return m, {"mk_pass": 0.0, "mk_gap": float(OPTION_C_043["sr_markup_gap"]), "mk_floor": -1.0, "mk_ceiling": 1.0}


MODELS = (("core, IFPRI SAM, INV", _core_ifpri), ("core, Infinity GEM SAM v1.1, SAV", _core_own), ("short run 0.4.3, Infinity GEM SAM v1.1", _short_run))
DIVERGENT = (("cmach pwe x1.10", {"pwe_scale": {"cmach": 1.10}}),
             ("cmach pwm x1.10", {"pwm_scale": {"cmach": 1.10}}),
             ("cmach pwm x0.80, pwe x1.05", {"pwm_scale": {"cmach": 0.80}, "pwe_scale": {"cmach": 1.05}}))


def rex_term(m, sol):
    v = sol.v
    return float(v["EXR"]) * float(np.sum((np.asarray(v["pwm"], float) - np.asarray(v["pwe"], float)) * m.rex))


def t1():
    dets, ok = [], True
    m = CGE.from_sam(paths.SAM_2023)
    ok &= m.rex_pricing == "transit"
    dets.append(f"default {m.rex_pricing}")
    os.environ["INFINITY_GEM_REX_PRICING"] = "legacy"
    try:
        m2 = CGE.from_sam(paths.SAM_2023)
        m3 = CGE.from_sam(paths.SAM_2023, rex_pricing="transit")
    finally:
        os.environ.pop("INFINITY_GEM_REX_PRICING", None)
    ok &= m2.rex_pricing == "legacy" and m3.rex_pricing == "transit"
    dets.append(f"INFINITY_GEM_REX_PRICING=legacy -> {m2.rex_pricing}; keyword wins -> {m3.rex_pricing}")
    try:
        CGE.from_sam(paths.SAM_2023, rex_pricing="margin")
        ok = False
        dets.append("unknown value NOT refused")
    except ValueError:
        dets.append("unknown value refused")
    ok &= float(np.sum(m.rex)) > 300.0                              # cmach's re-exports on IFPRI's 2023 SAM: P 345 bn
    dets.append(f"re-exports on IFPRI's SAM P {float(np.sum(m.rex)):.2f} bn")
    report("T1 the setting: default 'transit', INFINITY_GEM_REX_PRICING, keyword, refusal", ok, "; ".join(dets))


def t2_t3():
    pre = pre_engine()
    ok2, ok3, d2, d3 = True, True, [], []
    w2 = g2 = s2 = w3 = 0.0
    for label, build in MODELS:
        mt, extra = build(CGE)
        ml, _ = build(CGE, rex_pricing="legacy")
        mp, _ = build(pre.CGE)
        inv = float(np.sum(mt.qinv))
        for slabel, sh in DIVERGENT:
            spec = {**extra, **sh}
            a, b, c = mt.solve(spec), ml.solve(spec), mp.solve(spec)
            if not (a.ok and b.ok and c.ok):
                ok2 = ok3 = False
                d2.append(f"{label}, {slabel}: not solved ({a.ok}, {b.ok}, {c.ok})")
                continue
            # T2: transit closes every account
            wr = abs(float(a.v["WALRAS"])) / inv
            g = mt.gdp(a)
            gr = abs(g["nominal_expenditure"] - g["nominal_income"]) / abs(g["nominal_income"])
            S = mt.rebuild_sam(a)
            gap = (S.sum(axis=1) - S.sum(axis=0)).abs() / float(S.values.sum())
            if mt.closure == "keynesian":       # rebuild_sam books foreign saving at its benchmark (self.fsav x EXR), not the
                gap = gap.drop(["row", "s-i"])  # Keynesian closure's FSAVS: a separate reporting quirk under ANY shock (CHANGELOG.md, known issues)
            sr = float(gap.max())
            w2, g2, s2 = max(w2, wr), max(g2, gr), max(s2, sr)
            ok2 &= wr < 1e-9 and gr < 1e-8 and sr < 1e-8
            # T3: legacy = the pre-change engine to the bit, and its slack is the re-export term
            dd = maxdiff(b, c)
            wl = abs(float(b.v["WALRAS"]) - rex_term(ml, b)) / inv
            w3 = max(w3, wl)
            ok3 &= dd == 0.0 and wl < 1e-9 and abs(float(b.v["WALRAS"])) / inv > 1e-4
            d3.append(f"{label}, {slabel}: legacy-pre {dd:.0e}, slack {float(b.v['WALRAS']) / inv:+.4f} of I")
    report("T2 divergent world prices of the re-exported good: Walras slack 0, GDP exp = inc, rebuilt SAM balances (transit)",
           ok2, f"9 runs; max |slack|/I {w2:.1e}; max GDP gap {g2:.1e}; max account gap {s2:.1e} (short run: row and s-i "
           "left out)" + ("; " + "; ".join(d2) if d2 else ""))
    report("T3 'legacy' = the pre-change engine to the bit; its slack = EXR x sum((pwm - pwe) x rex)", ok3,
           f"max |slack - term|/I {w3:.1e}; " + "; ".join(d3))


def t4():
    pre = pre_engine()
    ok, det = True, []
    for label, build in MODELS:
        mt, extra = build(CGE)
        mp, _ = build(pre.CGE)
        oil = "cpetr" if "cpetr" in mt.C else "cchem"                 # IFPRI's SAM has no petroleum split
        cases = [(f"oil +30% ({oil})", {"pwm_scale": {oil: 1.3}}), ("tariffs x0.5", {"tm_scale": 0.5}),
                 ("investment -10%", {"qinv_scale": 0.9}),
                 ("cmach pwm and pwe x1.1", {"pwm_scale": {"cmach": 1.1}, "pwe_scale": {"cmach": 1.1}})]
        if label.startswith("short run"):
            cases.append(("peso +10%, erpt 0.5", {"exr": 1.1, "erpt": 0.5}))
        for slabel, sh in cases:
            spec = {**extra, **sh}
            a, c = mt.solve(spec), mp.solve(spec)
            d = maxdiff(a, c)
            ok &= a.ok and c.ok and d == 0.0
            det.append(f"{label[:10]}, {slabel} {d:.0e}")
    report("T4 transit = the pre-change engine to the bit when pwm = pwe for the re-exported good", ok, "; ".join(det))


def netted(model_build):
    """The same model calibrated on its SAM with the re-exports netted off both exports and imports (IFPRI's GAMS data)."""
    m, extra = model_build(CGE)
    s = m.sam0                                                       # the SAM as given to the model (before its home-consumption move)
    t = s.table.copy()
    for k, c in enumerate(m.C):
        if m.rex[k] > 0:
            t.loc[c, "row"] -= m.rex[k]
            t.loc["row", c] -= m.rex[k]
    return model_build(CGE, sam=SAM(t, dict(s.labels), "netted re-exports")), m, extra   # noqa: E501


def t5():
    ok, det = True, []
    for label, build in MODELS[:2]:
        (mn, _), mt, extra = netted(build)
        ok &= float(np.sum(mn.rex)) < 1e-6
        for slabel, sh in DIVERGENT:
            spec = {**extra, **sh}
            a, n = mt.solve(spec), mn.solve(spec)
            d = maxdiff(a, n, [k for k in REAL])
            ok &= a.ok and n.ok and d < 1e-8
            det.append(f"{label[:22]}, {slabel} {d:.1e}")
    report("T5 transit = the model on the SAM with re-exports netted off (IFPRI's GAMS data), real variables and prices", ok,
           "; ".join(det))


if __name__ == "__main__":
    t1()
    t2_t3()
    t4()
    t5()
    print(f"RX1: {sum(results)} of {len(results)} pass")
    sys.exit(0 if all(results) else 1)
