"""Unit tests for shared_judge_error_check.py that need no model.

Sa'Vonye Martin | The Ai Psychologist
"""

# =============================================================================
# SECTION 1: ABOUT THESE TESTS
# -----------------------------------------------------------------------------
# What this section does:
#   Checks the math against a small case worked out by hand, against every
#   smaller panel inside the demo, and against simulations where the right
#   answer is known.
#   Run with: python3 -m unittest discover -s tests
# =============================================================================

import contextlib
import io
import itertools
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import shared_judge_error_check as tool  # noqa: E402

# =============================================================================
# SECTION 2: THE ESTIMATE
# -----------------------------------------------------------------------------
# What this section does:
#   Tests the shared error on a hand worked case, on judges that share a
#   blind spot, and on judges that miss independently.
# =============================================================================


class Estimate(unittest.TestCase):
    def test_hand_worked_case(self):
        # Item 1: votes 1,1,1,1,0 give 0.8. Judges 1 and 0 miss by 0.2, -0.8.
        # Item 2: votes 0,0,0,0,0 give 0.0. Judges 1 and 1 miss by 1.0, 1.0.
        # Products: -0.16 and 1.00, average 0.42.
        # Human noise: 0.8 * 0.2 / 4 = 0.04 and 0, average 0.02.
        # Squares: 0.04, 0.64, 1, 1, average 0.67.
        shared, single = tool.shared_error(
            [[1, 0], [1, 1]], [[1, 1, 1, 1, 0], [0, 0, 0, 0, 0]]
        )
        self.assertAlmostEqual(shared, 0.40)
        self.assertAlmostEqual(single, 0.65)

    def test_matches_known_shared_error(self):
        # Clear blind items miss by 0.95 and contested ones by 0.5, so the
        # design sets the shared error: 0.15 * (0.9 * 0.9025 + 0.1 * 0.25).
        expected = 0.15 * (0.9 * 0.95**2 + 0.1 * 0.5**2)
        found = np.mean(
            [
                tool.shared_error(*tool.make_demo_data(seed=s)[:2])[0]
                for s in range(300)
            ]
        )
        self.assertAlmostEqual(found, expected, delta=0.004)

    def test_independent_judges_share_nothing(self):
        found = np.mean(
            [
                tool.shared_error(
                    *tool.make_demo_data(seed=s, blind_rate=0)[:2]
                )[0]
                for s in range(300)
            ]
        )
        self.assertAlmostEqual(found, 0.0, delta=0.002)

    def test_identical_judges_share_everything(self):
        judges, humans, _ = tool.make_demo_data()
        copies = np.repeat(judges[:, :1], 4, axis=1)
        shared, single = tool.shared_error(copies, humans)
        self.assertAlmostEqual(shared, single)


# =============================================================================
# SECTION 3: THE PANEL FORMULA
# -----------------------------------------------------------------------------
# What this section does:
#   Tests the panel formula against the measured error of every smaller panel
#   inside the demo, against a simulated panel of 17, and at its floor.
# =============================================================================


class Panel(unittest.TestCase):
    def test_formula_matches_every_smaller_panel(self):
        judges, humans, _ = tool.make_demo_data()
        shared, single = tool.shared_error(judges, humans)
        share = humans.mean(axis=1)
        noise = np.mean(share * (1 - share) / (humans.shape[1] - 1))
        for size in range(1, 5):
            measured = np.mean(
                [
                    np.mean((judges[:, list(c)].mean(axis=1) - share) ** 2)
                    for c in itertools.combinations(range(4), size)
                ]
            )
            self.assertAlmostEqual(
                measured - noise, tool.panel_error(shared, single, size)
            )

    def test_four_judges_predict_a_panel_of_seventeen(self):
        gaps = []
        for seed in range(100):
            judges, humans, p_true = tool.make_demo_data(
                seed=seed, n_judges=17
            )
            shared, single = tool.shared_error(judges[:, :4], humans)
            predicted = tool.panel_error(shared, single, 17)
            actual = np.mean((judges.mean(axis=1) - p_true) ** 2)
            gaps.append(predicted - actual)
        self.assertAlmostEqual(np.mean(gaps), 0.0, delta=0.004)

    def test_error_falls_but_never_below_the_floor(self):
        errors = [tool.panel_error(0.1, 0.2, n) for n in (1, 3, 9, 10**6)]
        self.assertEqual(errors, sorted(errors, reverse=True))
        self.assertGreater(errors[-1], 0.1)

    def test_empty_panel_is_refused(self):
        with self.assertRaises(ValueError):
            tool.panel_error(0.1, 0.2, 0)


# =============================================================================
# SECTION 4: INPUT CHECKS AND THE DEMO
# -----------------------------------------------------------------------------
# What this section does:
#   Tests that unusable tables are refused, and that the README shows exactly
#   what the demo prints, DEMO DATA label included.
# =============================================================================


class InputAndDemo(unittest.TestCase):
    def test_bad_tables_are_refused(self):
        good = [[1, 0], [0, 1]]
        for judges, humans in (
            ([[1], [0]], good),
            (good, [[1], [0]]),
            (good, [[1, 0]]),
            ([[1, 0.5], [0, 1]], good),
            ([[1, float("nan")], [0, 1]], good),
        ):
            with self.assertRaises(ValueError):
                tool.shared_error(judges, humans)

    def test_readme_shows_what_the_demo_prints(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            tool.main()
        printed = out.getvalue().strip()
        readme = (HERE.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn("DEMO DATA", printed)
        self.assertIn(printed, readme)


if __name__ == "__main__":
    unittest.main()
