"""Check SV1 (0.4.6, Fri 4 Dec 2026; a FIX, additive): every solution CGE.solve() returns carries a validity
report, sol.valid and sol.warnings (cge.solution_warnings), so a point that solves the model's equations but is not an
equilibrium of the economy (a price at or below zero, a negative quantity or factor return, or an active guard) is no longer
returned as a solution without a word. ok keeps its meaning; no number changes.

Why: a solver stress test of 2 Dec 2026 found converged short-run solutions with a negative rent, which solve() returned with
ok True and nothing else; the division guard max(x, 1e-12) and the bound of the saving rates to [-1, 1] reported nothing when
they were active.

Tests (each prints [PASS] or [FAIL]; exit 0 only if all pass):
  T1 the flags, one at a time: solution_warnings on the benchmark's variables is empty; then, each alone, a price set to 0, a
     household quantity set to -1, a negative return in a factor cell in use, guard hits, a saving rate pushed past 1 and a
     value that is not finite each give exactly one warning of their kind; a negative return in a cell NOT in use gives none.
  T2 valid points are reported valid: the benchmark and standard shocks (construction investment -10%, world chemical prices
     +30%, remittances -20%, tariffs abolished) in the investment, savings and short-run closures on IFPRI's 2023 SAM, and the
     default short run on Infinity GEM SAM v1.1 (Keynesian closure, markup pricing, the 0.4.3 gap rule) under oil +30%, tariffs x0.5
     and investment -10%: ok True, valid True, no warnings.
  T3 a known invalid point is flagged: the stress test's run R102 on the default short run (world import prices x1.302943,
     productivity x0.846107, transfers x1.467229): ok True (the equations hold), valid False, a negative rent (capital in
     absrv, about -0.4286) and the division guard active; R139 likewise (capital in absrv, about -0.9829).
  T4 nothing else moves: with the report off (cge.VALIDITY_REPORT = False) and on, the same solves give the same x, the same
     variables (every array of sol.v, byte for byte), ok, message and residual; off, valid is None and warnings ().

Runs without the suite's SAM, public-works and re-export pins (the default model, as the stress test ran it). Run:
  py -I -B -X utf8 checks/test_solution_validity.py        (about 1-2 minutes)
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
for _k in ("INFINITY_GEM_SAM_VERSION", "INFINITY_GEM_PW_VINTAGE", "INFINITY_GEM_REX_PRICING", "INFINITY_GEM_SETTING"):
    os.environ.pop(_k, None)                                        # the defaults under test, whatever the caller's environment
import numpy as np                                                  # noqa: E402

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from infinity_gem import cge as C                                       # noqa: E402
from infinity_gem import paths                                          # noqa: E402
from infinity_gem.cge import CGE, solution_warnings                     # noqa: E402
from infinity_gem.settings import OPTION_C_043, cge_kwargs, short_run_closure   # noqa: E402

results = []
SHOCKS = (("construction investment -10%", {"qinv_scale": {"ccons": 0.9}}),
          ("world chemical prices +30%", {"pwm_scale": {"cchem": 1.3}}),
          ("remittances -20%", {"remit_scale": 0.8}),
          ("tariffs abolished", {"tm_scale": 0.0}))
INVALID = (("R102", {"pwm_scale": 1.302943, "tfp_scale": 0.846107, "trg_scale": 1.467229}, -0.42857),
           ("R139", {"pwe_scale": 0.742663, "qg_scale": 1.291345, "tm_scale": {"coils": 0.0, "coliv": 0.0}}, -0.98287))


def report(name, ok, detail):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def short_run():
    """The default short run as the solver stress test built it (and check RX1's T2): Infinity GEM SAM v1.1 under '0.4.3 recommended'."""
    k = cge_kwargs("0.4.3 recommended", rice=True)
    path = k.pop("path")
    m = CGE.from_sam(path, **short_run_closure("0.4.3 recommended"), land="fixed", **k, pricing="markup")
    return m, {"mk_pass": 0.0, "mk_gap": float(OPTION_C_043["sr_markup_gap"]), "mk_floor": -1.0, "mk_ceiling": 1.0}


def kinds(ws):
    return [w.split(":")[0] for w in ws]


def t1():
    m = CGE.from_sam(paths.SAM_2023)
    b = m.solve()
    base = solution_warnings(b.v, use=m.use, mps=m.mps)
    dets, ok = [f"benchmark: {base or 'none'}"], base == []
    used = np.argwhere(m.use)[0]
    unused = np.argwhere(~m.use)
    cases = []

    def case(name, change, want, **kw):
        v = {k: (np.array(x, dtype=float, copy=True) if isinstance(x, np.ndarray) else x) for k, x in b.v.items()}
        change(v)
        got = solution_warnings(v, use=m.use, mps=m.mps, **kw)
        good = kinds(got) == ([want] if want else [])
        cases.append((name, good, got))

    case("PQ[0] = 0", lambda v: v["PQ"].__setitem__(0, 0.0), "price at or below zero")
    case("QH[0, 0] = -1", lambda v: v["QH"].__setitem__((0, 0), -1.0), "negative quantity")
    case("W in use = -0.1", lambda v: v["W"].__setitem__(tuple(used), -0.1), "negative factor return")
    if len(unused):
        case("W NOT in use = -0.1", lambda v: v["W"].__setitem__(tuple(unused[0]), -0.1), None)
    case("guard hits 2", lambda v: None, "guard active", guard_hits=2)
    case("saving rate past 1", lambda v: v.__setitem__("MPSADJ", 1.0 / float(np.max(np.abs(m.mps))) + 0.5), "guard active")
    case("QA[0] = NaN", lambda v: v["QA"].__setitem__(0, np.nan), "value not finite")
    for name, good, got in cases:
        ok &= good
        dets.append(f"{name} -> {got[0][:70] if got else 'none'}{'' if good else ' (WRONG: ' + repr(got)[:120] + ')'}")
    report("T1 the flags, one at a time (pure function)", ok, "; ".join(dets))


def t2():
    dets, ok = [], True
    models = [("IFPRI 2023 SAM, investment", CGE.from_sam(paths.SAM_2023), {}, SHOCKS),
              ("savings", CGE.from_sam(paths.SAM_2023, closure="savings"), {}, SHOCKS),
              ("short run (Keynesian)", CGE.from_sam(paths.SAM_2023, closure="keynesian", unemployed=("flab-n", "flab-p"),
                                                     capital="fixed"), {}, SHOCKS)]
    m, extra = short_run()
    models.append(("0.4.3 short run, Infinity GEM SAM v1.1", m, extra,
                   (("oil +30%", {"pwm_scale": {"cpetr": 1.3}}), ("tariffs x0.5", {"tm_scale": 0.5}),
                    ("investment -10%", {"qinv_scale": 0.9}))))
    for label, mdl, extra, shocks in models:
        n = 0
        for name, spec in (("benchmark", {}),) + tuple(shocks):
            s = mdl.solve({**extra, **spec} or None)
            n += 1
            good = s.ok and s.valid is True and list(s.warnings) == []
            if not good:
                ok = False
                dets.append(f"{label} / {name}: ok {s.ok}, valid {s.valid}, {list(s.warnings)[:2]}")
        dets.append(f"{label}: {n} solves")
    report("T2 the benchmark and standard shocks: ok, valid, no warnings", ok, "; ".join(dets))
    return m, extra


def t3(m, extra):
    dets, ok = [], True
    for rid, spec, rent in INVALID:
        s = m.solve({**extra, **spec})
        ws = list(s.warnings)
        W = np.asarray(s.v["W"], float)
        neg = [(m.F[i], m.A[j], float(W[i, j])) for i, j in zip(*np.nonzero(m.use & (W < 0)))]
        good = (s.ok and s.residual_max < 1e-7 and s.valid is False and "negative factor return" in kinds(ws)
                and "guard active" in kinds(ws) and len(neg) == 1 and neg[0][:2] == ("fcap", "absrv")
                and abs(neg[0][2] - rent) < 1e-4)
        ok &= good
        dets.append(f"{rid}: ok {s.ok} (residual {s.residual_max:.1e}), valid {s.valid}, {ws}")
    report("T3 the stress test's invalid converged short-run points are flagged", ok, "; ".join(dets))


def same(a, b):
    if a.ok != b.ok or a.message != b.message or a.residual_max != b.residual_max:
        return False
    if np.asarray(a.x).tobytes() != np.asarray(b.x).tobytes() or set(a.v) != set(b.v):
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


def t4(m_sr, extra):
    dets, ok = [], True
    m = CGE.from_sam(paths.SAM_2023)
    runs = [("IFPRI 2023 SAM benchmark", m, None), ("IFPRI 2023 SAM, chemicals +30%", m, {"pwm_scale": {"cchem": 1.3}}),
            ("0.4.3 short run, oil +30%", m_sr, {**extra, "pwm_scale": {"cpetr": 1.3}}),
            ("0.4.3 short run, R102 (invalid)", m_sr, {**extra, **INVALID[0][1]})]
    for name, mdl, spec in runs:
        C.VALIDITY_REPORT = False
        try:
            off = mdl.solve(spec)
        finally:
            C.VALIDITY_REPORT = True
        on = mdl.solve(spec)
        good = same(off, on) and off.valid is None and off.warnings == () and on.valid in (True, False)
        ok &= good
        dets.append(f"{name}: {'identical' if same(off, on) else 'DIFFERENT'}, off valid {off.valid}, on valid {on.valid}")
    report("T4 report off and on: the same x, variables, ok, message and residual, byte for byte", ok, "; ".join(dets))


if __name__ == "__main__":
    t1()
    m_sr, extra_sr = t2()
    t3(m_sr, extra_sr)
    t4(m_sr, extra_sr)
    n_pass = sum(results)
    print(f"\ntest_solution_validity: {n_pass}/{len(results)} passed")
    sys.exit(0 if n_pass == len(results) else 1)
