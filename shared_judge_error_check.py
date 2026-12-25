#!/usr/bin/env python3
"""Estimate how much error a panel of AI judges shares.

Sa'Vonye Martin | The Ai Psychologist
"""

# =============================================================================
# SECTION 1: ABOUT THIS FILE
# -----------------------------------------------------------------------------
# What this section does:
#   Explains what the script measures and where the idea comes from.
#
# When several AI judges grade the same items, averaging their verdicts
# cancels the mistakes each judge makes alone. It cannot cancel a mistake they
# all make together. This script estimates the size of that shared part from
# the judges' verdicts and a few human votes per item, then shows what a
# bigger panel can and cannot fix.
#
# Based on: Li, Yu, Sheng, Wang and Wu, "Rubric-as-a-Variable: A Large-Scale
# Controlled Study of Rubric Design Properties and LLM-Judge Reliability",
# arXiv:2612.22475, December 14, 2026. https://arxiv.org/abs/2612.22475
# Authors' code: https://github.com/Chao1208/rubric-as-a-variable
#
# This is a simplified version of the estimator in Section 4.4 of the paper.
# The README lists what was simplified. The demo data is simulated.
#
# Runs locally with Python 3.10+ and numpy. No API key and no model.
# =============================================================================

import itertools

import numpy as np

# =============================================================================
# SECTION 2: SETTINGS
# -----------------------------------------------------------------------------
# What this section does:
#   Holds the numbers behind the demo: how many items, human votes and judges
#   to simulate, how often the judges share a blind spot, the random seed, and
#   the panel sizes to print. It also holds the version of this release.
# =============================================================================

__version__ = "0.1.0"

DEMO_SEED = 3
DEMO_ITEMS = 300
DEMO_HUMANS = 5
DEMO_JUDGES = 4
DEMO_BLIND_RATE = 0.15
PANEL_SIZES = (1, 3, 5, 9, 17)

# =============================================================================
# SECTION 3: DEMO DATA (REPLACE WITH YOUR OWN)
# -----------------------------------------------------------------------------
# What this section does:
#   Simulates the two tables the estimate needs. Every number is made up.
#     judges: one row per item, one column per judge, 1 = pass, 0 = fail
#     humans: one row per item, one column per human vote, 1 = pass, 0 = fail
#   Each item has a true pass rate, which is the share of people who would
#   pass it: 0.05, 0.50 or 0.95. On about 15 percent of the items every judge
#   gives the same verdict, and on the clear items that verdict is wrong.
# =============================================================================


def make_demo_data(
    seed=DEMO_SEED,
    n_items=DEMO_ITEMS,
    n_humans=DEMO_HUMANS,
    n_judges=DEMO_JUDGES,
    blind_rate=DEMO_BLIND_RATE,
):
    """Return simulated judges, humans and the true pass rate per item."""
    rng = np.random.default_rng(seed)
    p_true = rng.choice([0.05, 0.5, 0.95], size=n_items, p=[0.45, 0.10, 0.45])
    humans = rng.binomial(1, p_true[:, None], size=(n_items, n_humans))
    blind = rng.random(n_items) < blind_rate
    wobble = rng.normal(0, 0.05, (n_items, n_judges))
    judges = rng.binomial(1, np.clip(p_true[:, None] + wobble, 0, 1))
    judges[blind] = (p_true[blind, None] < 0.5).astype(int)
    return judges, humans, p_true


# =============================================================================
# SECTION 4: SHARED ERROR ESTIMATE
# -----------------------------------------------------------------------------
# What this section does:
#   Takes each judge's miss on an item, which is the verdict minus the share
#   of human votes that passed it. If two judges miss independently, their
#   misses multiply to about zero on average. If they miss together, the
#   product stays above zero, and that average is the shared error.
#
#   Five votes only approximate what people think, and that sampling noise is
#   in every judge's miss, so it would pass for shared error. The script
#   estimates the noise from the votes and subtracts it. A shared error at or
#   below zero means that none was detected.
# =============================================================================


def check_votes(name, table):
    """Return the table as numbers, or raise ValueError if it is unusable."""
    table = np.asarray(table, dtype=float)
    if table.ndim != 2 or table.shape[0] < 1 or table.shape[1] < 2:
        raise ValueError(f"{name} needs rows of items and 2 or more columns")
    if not np.isin(table, (0, 1)).all():
        raise ValueError(f"{name} may hold only 0 and 1, with no gaps")
    return table


def shared_error(judges, humans):
    """Return the shared error and the average error of a single judge."""
    judges = check_votes("judges", judges)
    humans = check_votes("humans", humans)
    if len(judges) != len(humans):
        raise ValueError("judges and humans need the same number of items")

    votes = humans.shape[1]
    human_share = humans.mean(axis=1)
    misses = judges - human_share[:, None]
    pairs = itertools.combinations(range(judges.shape[1]), 2)
    together = np.mean(
        [np.mean(misses[:, a] * misses[:, b]) for a, b in pairs]
    )

    # Unbiased estimate of the sampling variance of the human vote share.
    human_noise = np.mean(human_share * (1 - human_share) / (votes - 1))
    shared = together - human_noise
    single = np.mean(misses**2) - human_noise
    return float(shared), float(single)


# =============================================================================
# SECTION 5: WHAT A BIGGER PANEL CAN AND CANNOT FIX
# -----------------------------------------------------------------------------
# What this section does:
#   Predicts the error of a panel that averages its verdicts:
#     shared + (single - shared) / panel size
#   The second part shrinks as judges are added. The first part does not, so
#   it is the floor. Sizes above your own panel assume that the added judges
#   behave like the ones you already have.
# =============================================================================


def panel_error(shared, single, size):
    """Return the expected error when a panel of this size is averaged."""
    if size < 1:
        raise ValueError("a panel needs at least 1 judge")
    return shared + (single - shared) / size


# =============================================================================
# SECTION 6: DEMO RUN
# -----------------------------------------------------------------------------
# What this section does:
#   Runs the estimate on the simulated data and prints the result.
# =============================================================================


def main():
    """Print the shared error and the panel sizes for the demo data."""
    judges, humans, _ = make_demo_data()
    shared, single = shared_error(judges, humans)

    print("DEMO DATA: simulated votes, not results from any real model")
    print(f"Error of a single judge: {single:.3f}")
    print(f"Shared error (the floor): {shared:.3f}")
    print(f"Part of the error that is shared: {shared / single:.0%}")
    print()
    print("Judges on the panel   Expected error")
    for size in PANEL_SIZES:
        print(f"{size:>19}   {panel_error(shared, single, size):>14.3f}")


if __name__ == "__main__":
    main()
