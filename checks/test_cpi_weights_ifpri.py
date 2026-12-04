"""Check CW1 (0.4.6, Fri 4 Dec 2026; an OPT-IN option, the default unchanged): IFPRI's CPI weights,
CGE(..., cpi_weights="ifpri").

The CPI is the numeraire, and government transfers are indexed to it, so its basket is part of the model. The engine weights
it by households' market purchases at its benchmark prices, all 1 (cpi_weights="sam", the default). IFPRI's standard model
weights the same consumption shares by its base composite prices PQ0, which carry sales taxes and trade margins (its
quantities are measured in other units): cwts_c = hc_c x PQ0_c / sum(hc x PQ0) (cge.ifpri_cpi_weights). Until now a script
had to overwrite CGE.cwts by hand to match IFPRI's index (validation/ifpri/matched_cpi_test.py and a full-size comparison of
4 Dec 2026); the option computes the weights from the engine's own calibrated data for the SAM in use.

Tests (each prints [PASS] or [FAIL]; exit 0 only if all pass):
  T1 the default is today's engine, bit for bit: cpi_weights is "sam" by default, and CGE.cwts equals hc / sum(hc) computed
     here from the model's SAM table, exactly (IFPRI's 2023 SAM, investment closure; the full netted SAM, savings closure,
     IFPRI-style margins); the option changes nothing but the weights: a model built with "ifpri" whose weights are set back
     to the default's solves to the same x and variables, byte for byte (benchmark and two shocks); an unknown value is
     refused.
  T2 the option's vector equals the scripts': on the full netted SAM (validation/ifpri_full/gams_ph/sam_netted.csv, with its
     re-exports netted as validation/ifpri_full/build_full_package.py nets them) and on the nine-sector SAM
     (validation/ifpri/gams_ph/sam_netted.csv, the formulas of validation/ifpri/matched_cpi_test.py), within 1e-12.
  T3 the full-size GAMS benchmark (validation/ifpri_full, IFPRI's model solved in GAMS on 18 Nov 2026; 488 results: two
     closures, four shocks, 61 results each): with margins="split" and cpi_weights="ifpri" every result is within 0.0001
     percentage points of IFPRI's; with the default weights, after nominal results are re-expressed in IFPRI's CPI and real
     imports in IFPRI's units, 474 of the 488 are within 0.001 pp (largest gap about 0.045 pp, tobacco output under T4):
     the difference is the basket, which also moves real results through the transfers indexed to it.

Inputs: validation/ifpri_full/gams_ph/sam_netted.csv and ifpri_results.csv, validation/ifpri_full/build_full_package.py (the
agricultural activities of shock T4), validation/ifpri/gams_ph/sam_netted.csv; the suite reports NOT RUN where one is absent.
Run:  py -I -B -X utf8 checks/test_cpi_weights_ifpri.py        (about 2-4 minutes)
"""
from __future__ import annotations

import ast
import os
import re
import sys
import warnings
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
for _k in ("INFINITY_GEM_SAM_VERSION", "INFINITY_GEM_PW_VINTAGE", "INFINITY_GEM_REX_PRICING", "INFINITY_GEM_SETTING"):
    os.environ.pop(_k, None)                                        # the defaults under test, whatever the caller's environment
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from infinity_gem import paths                                          # noqa: E402
from infinity_gem.cge import CGE                                        # noqa: E402
from infinity_gem.sam import SAM                                        # noqa: E402

FULL = ROOT / "validation" / "ifpri_full"
NINE = ROOT / "validation" / "ifpri" / "gams_ph" / "sam_netted.csv"
results = []


def report(name, ok, detail):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def ifpri_side(t):
    """IFPRI's base quantities and CPI weights from a netted SAM, as IFPRI's data are built (re-exports netted off exports and
    imports; the margin split made before the netting). Returns (weights by commodity, IFPRI's import quantities QM0, imports
    net of re-exports)."""
    A = [c for c in t.index if c.startswith("a")]
    C = [c for c in t.index if c.startswith("c")]
    H = [c for c in t.index if c.startswith("hhd")]
    out_val = t.loc[A, C].sum()
    exp_, imp = t.loc[C, "row"].copy(), t.loc["row", C].copy()
    rex = (exp_ - out_val).clip(lower=0)
    exp_n, imp_n = exp_ - rex, imp - rex
    QD0 = (out_val - exp_n).clip(lower=0)
    share_d = (QD0 / (QD0 + imp)).fillna(1.0)
    trcdom, trcimp = t.loc["trc", C] * share_d, t.loc["trc", C] * (1 - share_d)
    PDD0 = ((QD0 + trcdom) / QD0.where(QD0 > 0)).fillna(1.0)
    PM0 = PDD0.where(QD0 > 0, 1.0)
    QM0 = (imp_n + t.loc["mtax", C] + trcimp) / PM0
    PQ0 = (t.loc[C].sum(axis=1) - exp_) / (QD0 + QM0)
    cw = t.loc[C, H].sum(axis=1) / t.loc[C, H].values.sum()
    return cw * PQ0 / (cw * PQ0).sum(), QM0, imp_n


def nine_side(t):
    """The formulas of validation/ifpri/matched_cpi_test.py (a SAM without re-exports)."""
    A = [c for c in t.index if c.startswith("a")]
    C = [c for c in t.index if c.startswith("c")]
    H = [c for c in t.index if c.startswith("hhd")]
    out_val = t.loc[A, C].sum()
    QE0 = t.loc[C, "row"]
    QD0 = (out_val - QE0).clip(lower=0)
    imp = t.loc["row", C]
    share_d = (QD0 / (QD0 + imp)).fillna(1.0)
    trcdom, trcimp = t.loc["trc", C] * share_d, t.loc["trc", C] * (1 - share_d)
    PDD0 = ((QD0 + trcdom) / QD0.where(QD0 > 0)).fillna(1.0)
    PM0 = PDD0.where(QD0 > 0, 1.0)
    QM0 = (imp + t.loc["mtax", C] + trcimp) / PM0
    PQ0 = (t.loc[C].sum(axis=1) - QE0) / (QD0 + QM0)
    cwts = t.loc[C, H].sum(axis=1) / t.loc[C, H].values.sum()
    return cwts * PQ0 / (cwts * PQ0).sum()


def same(a, b):
    if a.ok != b.ok or a.message != b.message or a.residual_max != b.residual_max or set(a.v) != set(b.v):
        return False
    if np.asarray(a.x).tobytes() != np.asarray(b.x).tobytes():
        return False
    for k in a.v:
        x, y = a.v[k], b.v[k]
        if isinstance(x, (str, dict)) or x is None:
            if x != y:
                return False
            continue
        x, y = np.asarray(x), np.asarray(y)
        if x.dtype != y.dtype or x.shape != y.shape or x.tobytes() != y.tobytes():
            return False
    return True


def full_sam():
    return SAM(pd.read_csv(FULL / "gams_ph" / "sam_netted.csv", index_col=0), {}, "full 2023 SAM, IFPRI netting")


def t1():
    dets, ok = [], True
    for label, m in (("IFPRI 2023 SAM, investment", CGE.from_sam(paths.SAM_2023)),
                     ("full netted SAM, savings, split margins", CGE(full_sam(), closure="savings", margins="split"))):
        t = m.sam.table
        hc = t.loc[m.C, m.H].sum(axis=1).values - 0.0
        exact = m.cpi_weights == "sam" and np.asarray(m.cwts).tobytes() == (hc / hc.sum()).tobytes()
        ok &= exact
        dets.append(f"{label}: default '{m.cpi_weights}', cwts = hc / sum(hc) exactly: {exact}")
    base = CGE.from_sam(paths.SAM_2023)
    opt = CGE.from_sam(paths.SAM_2023, cpi_weights="ifpri")
    moved = float(np.abs(opt.cwts - base.cwts).max())
    opt.cwts = base.cwts.copy()
    n = 0
    for spec in (None, {"pwm_scale": {"cchem": 1.3}}, {"remit_scale": 0.8}):
        a, b = base.solve(spec), opt.solve(spec)
        n += same(a, b)
    ok &= n == 3 and moved > 1e-6
    dets.append(f"'ifpri' weights moved by up to {moved:.4f}; set back: {n} of 3 solves identical byte for byte")
    try:
        CGE.from_sam(paths.SAM_2023, cpi_weights="paasche")
        refused = False
    except ValueError:
        refused = True
    ok &= refused
    dets.append(f"unknown value refused: {refused}")
    report("T1 the default is today's engine, bit for bit; the option changes the weights only", ok, "; ".join(dets))


def t2():
    dets, ok = [], True
    for label, sam, ref_fn in (("full netted SAM", full_sam(), lambda t: ifpri_side(t)[0]),
                               ("nine-sector SAM", SAM(pd.read_csv(NINE, index_col=0), {}, "nine sectors"), nine_side)):
        m = CGE(sam, closure="savings", margins="split", cpi_weights="ifpri")
        ref = ref_fn(sam.table).reindex(m.C).values
        d = float(np.max(np.abs(m.cwts - ref)))
        good = d <= 1e-12 and abs(float(m.cwts.sum()) - 1.0) <= 1e-12
        ok &= good
        dets.append(f"{label}: {len(ref)} weights, largest gap {d:.1e}, sum {float(m.cwts.sum()):.15f}")
    report("T2 the option's vector = IFPRI's weights as the validation scripts compute them (1e-12)", ok, "; ".join(dets))


def t3():
    t = pd.read_csv(FULL / "gams_ph" / "sam_netted.csv", index_col=0)
    w, QM0, imp_n = ifpri_side(t)
    src = (FULL / "build_full_package.py").read_text(encoding="utf-8")
    agri = ast.literal_eval(re.search(r"^AGRI = (\[.*?\])", src, re.S | re.M).group(1))   # the package's list of codes
    A = [c for c in t.index if c.startswith("a")]
    ag = ["a" + x for x in agri if "a" + x in A]
    shocks = {"T1": {"pwm_scale": {"cchem": 1.10}}, "T2": {"qinv_scale": {"ccons": 0.90}}, "T3": {"remit_scale": 0.90},
              "T4": {"tfp_scale": {a: 1.05 for a in ag}}}
    ifp = pd.read_csv(FULL / "gams_ph" / "ifpri_results.csv")
    ifp["closure"], ifp["shock"] = ifp.closure.str.upper(), ifp.shock.str.upper()
    sam = SAM(t, {}, "full 2023 SAM, IFPRI netting")
    gaps = {}
    for variant in ("sam", "ifpri"):
        rows = []
        for cl, closure in (("SAV", "savings"), ("INV", "investment")):
            m = CGE(sam, closure=closure, margins="split", cpi_weights=variant)
            wv = w.loc[m.C].values
            b = m.solve()
            if not b.ok:
                return report("T3 the full-size GAMS benchmark", False, f"{variant} {cl}: the benchmark did not solve")
            u = (QM0 / imp_n.where(imp_n > 0)).fillna(0.0).loc[m.C].values     # IFPRI import units per engine unit
            sub = ifp[ifp.closure == cl]
            base = sub[sub.shock == "BASE"].set_index(["group", "item"])["value"]
            for sh, spec in shocks.items():
                s = m.solve(spec)
                if not s.ok:
                    return report("T3 the full-size GAMS benchmark", False, f"{variant} {cl} {sh}: did not solve")
                k = float(wv @ (s["PQ"] / b["PQ"]))                              # IFPRI's CPI at the solution (base = 1)
                cur = sub[sub.shock == sh].set_index(["group", "item"])["value"]
                it = [("MACRO", "RGDP", m.gdp(s)["real"] / m.gdp(b)["real"]), ("MACRO", "RCONS", s["QH"].sum() / b["QH"].sum()),
                      ("MACRO", "REXP", s["QE"].sum() / b["QE"].sum()),
                      ("MACRO", "RIMP", float(u @ s["QM"]) / float(u @ b["QM"])), ("MACRO", "EXR", s["EXR"] / b["EXR"] / k)]
                it += [("WF", f, s["WF"][i] / b["WF"][i] / k) for i, f in enumerate(m.F)]
                it += [("QA", a, s["QA"][i] / b["QA"][i]) for i, a in enumerate(m.A)]
                it += [("RCONSH", h, s["QH"][:, i].sum() / b["QH"][:, i].sum()) for i, h in enumerate(m.H)]
                for g, i, r in it:
                    rows.append(abs((r - 1) * 100 - (cur[(g, i)] / base[(g, i)] - 1) * 100))
        gaps[variant] = np.array(rows)
    a, b_ = gaps["sam"], gaps["ifpri"]
    n_a = int((a < 0.001).sum())
    ok = len(a) == 488 and len(b_) == 488 and float(b_.max()) < 1e-4 and n_a == 474 and abs(float(a.max()) - 0.0445) < 0.001
    report("T3 the full-size GAMS benchmark, 488 results: 'ifpri' within 0.0001 pp; the default 474 within 0.001 pp", ok,
           f"cpi_weights='ifpri': {int((b_ < 1e-4).sum())} of {len(b_)} within 0.0001 pp, largest {float(b_.max()):.1e} pp; "
           f"default, re-expressed: {n_a} of {len(a)} within 0.001 pp, largest {float(a.max()):.4f} pp")


if __name__ == "__main__":
    t1()
    t2()
    t3()
    n_pass = sum(results)
    print(f"\ntest_cpi_weights_ifpri: {n_pass}/{len(results)} passed")
    sys.exit(0 if n_pass == len(results) else 1)
