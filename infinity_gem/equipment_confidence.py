"""The 2026 business-confidence channel on durable equipment investment (0.4.4, 25 Nov 2026; OPT-IN, DEFAULT OFF; check EQC1). RESEARCH, NOT FOR CITATION.

What it is. Infinity GEM's real investment demand is exogenous by commodity (the SAM's investment times the baseline path, the scenario's
qinv_scale, the BSP rule's exp(-theta r/100) and, opt-in, the accelerator sr_accelerator). In 2026 PSA's durable equipment fell 6.6%
(Q1-Q3, y/y) while the model's equipment moves only with the rule and the accelerator. The BSP Business Expectations Survey (BES)
shows business confidence collapsing from March 2026 (the Middle East conflict and the oil spike; pessimists cite fuel and energy
costs, inflation and the Middle East: BES_09M2026 p. 3). This channel lowers the level of equipment investment on the HISTORICAL
path by the measured 2026 confidence gap times an elasticity estimated on Philippine data:

    factor_t = exp(b x G_t / 100) on the equipment commodities' investment (cmach, cmetl, coman), years 2026 and 2027,

  b   = 0.4007 (s.e. 0.0700; p < 0.001; 47 quarters 2008Q4-2025Q4; R2 0.36): y/y log growth of PSA durable equipment (0012B5BEXQ1)
        on the 4-quarter change in the BES overall confidence index, lagged one quarter, with the accelerator's own driver
        (household + government consumption + exports, lagged one quarter); OLS, Newey-West (4) errors; the accelerator sample
        (2002-2019 and 2023-2025, where the BES exists). Robust: 2008-2019 only 0.393 (0.072); with the real-rate change and public
        construction 0.442 (0.059). Adding it leaves the driver's coefficient as it was (2.50 without, 2.55 with: no double count
        with the accelerator). It is an equipment effect: on private construction 0.049 (s.e. 0.115), not significant.
  G   = the BES gap (index points) against the pre-shock reference, read with the estimate's one-quarter lag: 2026 -13.52, 2027
        -13.74. Reference: the monthly survey's own January-February 2026 mean (4.55) less the quarterly survey's Q1 seasonal
        deviation (-0.79), i.e. 5.34 (the 2026 monthly survey is a new design, not comparable with the 2025 quarterly levels);
        months after September 2026 (the last report on disk) and 2027 = the no-change forecast (a rule set on 15 Oct 2026).
  => 2026 factor 0.9473 (b -/+ 1 s.e.: 0.9563 / 0.9383); 2027 0.9464 (0.9556 / 0.9374).
Source of every number: preshock/equipment_confidence_estimate.py (outputs research/row186_equipment_25Nov2026/out/eqc_estimate_*.md);
design note a design note (not included).

Where it acts. Only on paths that carry ALL FOUR shocks (the historical 2026 path), as the BSP's observed 2026 decisions do in
scenarios/row83_04_misses_2026 ('obs'): the confidence gap is a measured outcome of 2026 as a whole, which no single shock owns, so
oil alone, public works alone, the peso alone and the no-shock path are run without it (the multiplier and the one-shock inflation
targets are unchanged). The equipment commodities: Infinity GEM SAM v1.1 investment in machinery (cmach, P1,438 bn of P5,746 bn), metal
products (cmetl) and other manufacturing (coman, incl. furniture): PSA's durable equipment; construction (ccons), breeding stock
(coliv) and services are not equipment. All three are private by the accelerator's own convention ('public': 'psa' gives a public
share to construction only). It enters as a scenario qinv_scale factor, so the accelerator (when on) adds its own private part on top
in pesos (dynamic._acc_apply) and the BSP rule's scale multiplies both.

How to switch it on. Environment INFINITY_GEM_EQUIP_CHANNEL = "bes" (central), "beslo" (b - 1 s.e.) or "beshi" (b + 1 s.e.), read by
scenarios/combined_revised.Runs; or Runs(..).equipment_channel = name. Unset (default) = the model exactly as before, to the bit.
"""
import math
import os

ESTIMATE = {"b": 0.4006785160455593, "se": 0.0699842177917637, "n": 47, "r2": 0.35574251233730125, "spec": "E2",
            "dependent": "PSA 0012B5BEXQ1 durable equipment, y/y log growth x 100",
            "regressors": "driver C+G+X y/y lagged one quarter; BES overall CI 4-quarter change lagged one quarter",
            "sample": "2008Q4-2025Q4 (2002-2019 and 2023-2025 where the BES exists)", "errors": "Newey-West (4)",
            "script": "preshock/equipment_confidence_estimate.py", "output": "research/row186_equipment_25Nov2026/out/eqc_estimate_20261125_0849.md"}
BES_GAP = {2026: -13.521572692095077, 2027: -13.736981757877277}   # index points, one-quarter lag, no-change after September 2026
EQUIPMENT = ("cmach", "cmetl", "coman")
VARIANTS = {"bes": 0.0, "beslo": -1.0, "beshi": 1.0}                # b + k x s.e.
ENV = "INFINITY_GEM_EQUIP_CHANNEL"


def check(name):
    if name is None:
        return None
    name = str(name).strip()
    if not name:
        return None
    if name not in VARIANTS:
        raise ValueError(f"{ENV} must be one of {sorted(VARIANTS)} or unset (got {name!r})")
    return name


def from_env():
    """The variant named by INFINITY_GEM_EQUIP_CHANNEL, or None (unset or empty: the channel is off)."""
    return check(os.environ.get(ENV))


def elasticity(name: str) -> float:
    return ESTIMATE["b"] + VARIANTS[check(name)] * ESTIMATE["se"]


def factors(name: str) -> dict:
    """{year: factor on equipment investment} for the variant."""
    b = elasticity(name)
    return {t: math.exp(b * g / 100.0) for t, g in BES_GAP.items()}


def shocks(m, name: str) -> dict:
    """{year: {"qinv_scale": {c: factor}}} for the equipment commodities this SAM invests in (m: the CGE model, with .C and
    .qinv); refuses a SAM with none of them."""
    inv = {c for i, c in enumerate(m.C) if float(m.qinv[i]) > 0}
    cs = [c for c in EQUIPMENT if c in inv]
    if not cs:
        raise ValueError(f"no equipment commodity {EQUIPMENT} carries investment in this SAM")
    return {t: {"qinv_scale": {c: f for c in cs}} for t, f in factors(name).items()}
