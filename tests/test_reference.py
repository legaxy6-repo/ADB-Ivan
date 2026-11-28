"""Reference checks: the exact model reproduces the numbers the brief prints.

Run from the repo root:   python -m pytest tests/test_reference.py -q        (well under a second)

What is pinned here, and nowhere else in tests/:
  * Table 2: the compound-Poisson earthquake rates lambda_1..4 and the total rate Lambda of each country;
  * the shared-event rate c = 0.5 * (P(TJK|KGZ) * Lambda_KGZ + P(KGZ|TJK) * Lambda_TJK);
  * the annual probability of no earthquake payout (92.62%), the 2 x 2 precipitation-trigger law
    (96.526% / 1.474% / 1.474% / 0.526%) and the probability of no payout of any kind (89.40%);
  * Table 5 (the brief's validation table; the proposal calls it "Table 7"): the five focus targets of the
    five scenarios at the precision the brief prints them.

The brief itself is not in the repository. The printed values below were transcribed from it by the repository
owner; each check formats the model's value with the brief's number of digits and compares the strings, so a
change that moves any printed digit fails here.

Complementary, not duplicated: tests/test_tilt.py::test_exact_targets_reproduce_the_official_exact_solver_references
compares the same five targets at full precision (rel 1e-12) with the official exact solver's own values recorded
in results/official/validation/*.csv. This file pins the model to the brief's printed table instead.

Needs only the in-repo model: no official package, no QJLB_ROOT, so it runs (and must pass) with or without it.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from jointloss.model import (COND, SCENARIOS, TAILS, annual_distribution, cp_rates,   # noqa: E402
                             exact_targets, quake_annual, rain_annual)

# Table 2: lambda_1..lambda_4 and the total Lambda, six decimals as printed.
TABLE2 = {
    "KGZ": (("0.016147", "0.005498", "0.006215", "0.011743"), "0.039604"),
    "TJK": (("0.022711", "0.004020", "0.002915", "0.010395"), "0.040041"),
}

# Table 5, as printed. Columns, in the order of jointloss.model.TARGETS:
# expected principal loss (USD m), joint attachment probability, portfolio loss exceedance probability
# P(L > USD 80m), portfolio stop-loss payout (USD), both-bonds-exhausted probability.
TABLE5 = {
    "adb-base":         ("10.06m", "4.414%", "1.205%", "USD 282,355", "0.0032%"),
    "adb-independent":  ("10.06m", "2.716%", "0.719%", "USD 171,266", "0.0004%"),
    "adb-common-shock": ("10.06m", "5.053%", "1.607%", "USD 385,043", "0.0044%"),
    "adb-rain-stress":  ("11.17m", "7.046%", "1.322%", "USD 306,286", "0.0069%"),
    "adb-rain-cover":   ("9.97m", "4.414%", "0.700%", "USD 170,927", "0.0032%"),
}


def _totals():
    """Total earthquake rates Lambda_KGZ, Lambda_TJK and the shared-event rate c of the base scenario."""
    _, L1 = cp_rates(TAILS["KGZ"])
    _, L2 = cp_rates(TAILS["TJK"])
    return L1, L2, 0.5 * (COND[0] * L1 + COND[1] * L2)


@pytest.mark.parametrize("country", ["KGZ", "TJK"])
def test_table2_earthquake_rates(country):
    lam, total = cp_rates(TAILS[country])
    printed_lam, printed_total = TABLE2[country]
    assert [f"{x:.6f}" for x in lam] == list(printed_lam)
    assert f"{total:.6f}" == printed_total
    assert (lam > 0).all()
    assert lam.sum() == pytest.approx(total, rel=1e-14)        # the four class rates add up to the total rate


def test_shared_event_rate_c():
    L1, L2, c = _totals()
    assert f"{c:.7f}" == "0.0029667"
    assert 0 < c < min(L1, L2)                                 # every country keeps a positive own-event rate


def test_probability_of_no_earthquake_payout():
    p00 = quake_annual(1.0)[0, 0]
    assert f"{100 * p00:.2f}%" == "92.62%"
    # Independent closed form: every jump leaves state (0, 0), so P(stay) = exp(-(own_1 + own_2 + shared)).
    L1, L2, c = _totals()
    assert p00 == pytest.approx(np.exp(-(L1 + L2 - c)), rel=1e-12)


def test_precipitation_trigger_law():
    rn = rain_annual(0.02, 1.0, 0.25)                          # index [r1, r2]
    printed = {(0, 0): "96.526", (1, 0): "1.474", (0, 1): "1.474", (1, 1): "0.526"}
    for (r1, r2), text in printed.items():
        assert f"{100 * rn[r1, r2]:.3f}" == text
    assert rn.sum() == pytest.approx(1.0, rel=1e-14)
    # Each country's annual trigger probability is q = 2%, so the printed table must have 2% marginals.
    assert rn[1, :].sum() == pytest.approx(0.02, rel=1e-12)
    assert rn[:, 1].sum() == pytest.approx(0.02, rel=1e-12)


def test_probability_of_no_payout_of_any_kind():
    P = annual_distribution(SCENARIOS["adb-base"])             # flat index 0 = (a, b, r1, r2) = (0, 0, 0, 0)
    assert P.sum() == pytest.approx(1.0, rel=1e-14)
    assert f"{100 * P[0]:.2f}%" == "89.40%"
    # The earthquake and precipitation blocks are independent, so the joint no-payout probability is their product.
    assert P[0] == pytest.approx(quake_annual(1.0)[0, 0] * rain_annual(0.02, 1.0, 0.25)[0, 0], rel=1e-14)


def test_table5_covers_exactly_the_five_scenarios():
    assert set(TABLE5) == set(SCENARIOS)


@pytest.mark.parametrize("name", list(TABLE5))
def test_table5_at_printed_precision(name):
    t = exact_targets(SCENARIOS[name])
    got = (f"{t[0]:.2f}m", f"{100 * t[1]:.3f}%", f"{100 * t[2]:.3f}%", f"USD {t[3] * 1e6:,.0f}", f"{100 * t[4]:.4f}%")
    assert got == TABLE5[name]
