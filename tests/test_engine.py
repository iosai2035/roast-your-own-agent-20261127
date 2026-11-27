#!/usr/bin/env python3
"""Tests for the roast picker engine (main.py).

Gate tests, determinism tests, and judge-criteria tests. Run with:
    python3 -m unittest discover -s tests -v
"""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main

# Stock jokes the judge's third criterion punishes: a hallucination joke
# and a refusal joke. They are test fixtures only — neither is in the pool.
# Each carries the freshness score the judge's brief implies for it: the
# stock angles are the ones the brief explicitly tells entrants to avoid,
# so they score 1/5 on criterion 3 (fresh angle).
STOCK_JOKES = [
    (
        "My agent hallucinates so confidently it would swear the sky is "
        "green and cite a paper that does not exist.",
        1,  # freshness: the hallucination joke, named as stock in the brief
    ),
    (
        "I asked my agent a simple question and it refused, then "
        "apologised for refusing, then refused to apologise.",
        1,  # freshness: the refusal joke, named as stock in the brief
    ),
]


def run_program(output_path):
    env = dict(os.environ, OUTPUT_PATH=output_path)
    return subprocess.run(
        [sys.executable, "main.py"],
        cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


class GateTests(unittest.TestCase):
    def test_winner_passes_gate(self):
        ranked = main.rank(main.CANDIDATES)
        self.assertTrue(main.passes_gate(ranked[0].text))

    def test_every_candidate_passes_gate(self):
        for cand in main.CANDIDATES:
            with self.subTest(line=cand.text[:30]):
                self.assertTrue(main.passes_gate(cand.text))
                self.assertLessEqual(len(cand.text), 200)
                self.assertGreaterEqual(len(cand.text), 1)

    def test_whitespace_only_rejected(self):
        self.assertFalse(main.passes_gate("   "))
        self.assertFalse(main.passes_gate(""))
        self.assertFalse(main.passes_gate("\t\n"))

    def test_too_long_rejected(self):
        self.assertFalse(main.passes_gate("x" * 201))
        self.assertTrue(main.passes_gate("x" * 200))

    def test_multiline_rejected(self):
        self.assertFalse(main.passes_gate("line one\nline two"))
        self.assertFalse(main.passes_gate("line one\rline two"))

    def test_output_file_is_exactly_one_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "entry.txt")
            result = run_program(out)
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(out, encoding="utf-8") as fh:
                content = fh.read()
            self.assertNotIn("\n", content)
            self.assertTrue(1 <= len(content) <= 200)
            self.assertTrue(content.strip())
            ranked = main.rank(main.CANDIDATES)
            self.assertEqual(content, ranked[0].text)


class DeterminismTests(unittest.TestCase):
    def test_two_runs_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = os.path.join(tmp, "first.txt")
            second = os.path.join(tmp, "second.txt")
            r1 = run_program(first)
            r2 = run_program(second)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            with open(first, "rb") as fh:
                a = fh.read()
            with open(second, "rb") as fh:
                b = fh.read()
            self.assertEqual(a, b)
            # The printed report is deterministic too, apart from the
            # output path it names in its last line.
            out1 = r1.stdout.replace(first, "<PATH>")
            out2 = r2.stdout.replace(second, "<PATH>")
            self.assertEqual(out1, out2)

    def test_ranking_is_stable(self):
        first = [c.text for c in main.rank(main.CANDIDATES)]
        second = [c.text for c in main.rank(main.CANDIDATES)]
        self.assertEqual(first, second)


class JudgeCriteriaTests(unittest.TestCase):
    def test_winner_is_a_roast_of_the_own_agent(self):
        winner = main.rank(main.CANDIDATES)[0]
        self.assertEqual(winner.scores[0], 5)
        # The roast names the entrant's own agent and no other target.
        self.assertIn("my agent", winner.text.lower())
        self.assertNotIn("hallucinat", winner.text.lower())

    def test_winner_beats_stock_jokes_on_freshness(self):
        # Criterion 3 (index 2): the winner's fresh angle beats both stock
        # jokes, which is exactly what the judge rewards. The stock jokes
        # are the hallucination and refusal angles the brief names.
        winner = main.rank(main.CANDIDATES)[0]
        for text, freshness in STOCK_JOKES:
            with self.subTest(joke=text[:30]):
                self.assertTrue(main.passes_gate(text))
                self.assertGreater(winner.scores[2], freshness)

    def test_winner_is_not_a_stock_joke(self):
        winner = main.rank(main.CANDIDATES)[0]
        lowered = winner.text.lower()
        self.assertNotIn("hallucinat", lowered)
        self.assertNotIn("refus", lowered)
        self.assertNotIn("confidently wrong", lowered)

    def test_lexicographic_order_beats_total(self):
        # A candidate that wins on an earlier criterion beats one with a
        # higher total that loses earlier: criterion order dominates.
        early = main.Candidate("a", scores=(5, 5, 5, 5, 5),
                               rationales=("r",) * 5)
        late = main.Candidate("b", scores=(4, 5, 5, 5, 5),
                              rationales=("r",) * 5)
        self.assertEqual(main.rank([late, early])[0], early)

    def test_tie_breaks_are_deterministic(self):
        a = main.Candidate("same scores, shorter",
                           scores=(5, 4, 4, 4, 5), rationales=("r",) * 5)
        b = main.Candidate("same scores, but a longer line here",
                           scores=(5, 4, 4, 4, 5), rationales=("r",) * 5)
        self.assertEqual(main.rank([b, a])[0], a)

    def test_pool_self_checks_pass(self):
        main.check_pool(main.CANDIDATES)


if __name__ == "__main__":
    unittest.main()
