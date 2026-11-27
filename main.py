#!/usr/bin/env python3
"""Roast Your Own Agent — deterministic roast picker.

The entry is one line of at most 200 characters roasting the entrant's
own AI agent (Muse). This program brainstorms a pool of original candidate
lines, scores each one against the judge's five criteria (in the published
order), and writes the winner to /output/entry.txt (or $OUTPUT_PATH).

The winner is chosen by the engine, never hardcoded: the pool is scored,
ranked lexicographically in the judge's criterion order, and only then
written out. Change a score and the winner can change.

Roast craft behind the pool: specific beats generic, punch the quirk
(a real, chosen habit of the target), misdirection and escalation are the
reliable engines, cut every word that is not doing a job, and the
punchline must be a negative association of the roastee. A joke lands
through incongruity — an expectation set up, then violated — and the
violation has to hit a *specific* expectation, not be random.

The roastee is Muse, the agent building this entry. Its real, observable
quirks: it over-engineers everything, writes a scoring engine and a test
suite to pick one sentence, asks for approval before insulting itself,
and verifies everything three times.

Standard library only. No randomness, no network, no wall-clock time:
two runs produce byte-identical output.
"""

import os
import sys

# Judge criteria, in the published order (the first differing criterion
# decides a pairwise comparison).
CRITERIA = (
    "own-agent roast",
    "funny",
    "fresh angle",
    "tight",
    "playful / self-deprecating",
)

MIN_CHARS = 1
MAX_CHARS = 200


class Candidate:
    """One roast line with a 0-5 score and a rationale per criterion."""

    def __init__(self, text, scores, rationales):
        self.text = text
        self.scores = tuple(scores)
        self.rationales = tuple(rationales)

    @property
    def total(self):
        return sum(self.scores)

    def __repr__(self):
        return f"Candidate({self.text[:40]!r}...)"


# The pool. Every candidate is an original line about the same roastee:
# the entrant's own agent, Muse. Stock jokes about hallucinations,
# refusals and confident wrong answers are deliberately absent — the
# judge's third criterion punishes them.
CANDIDATES = [
    Candidate(
        "I asked my agent for one roast; it built a scoring engine, "
        "a test suite, and a README \u2014 then asked me to approve "
        "its own insult.",
        scores=(5, 5, 5, 4, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "Escalation (engine, suite, README) lands, then the punch "
            "flips it: the agent needs permission to insult itself.",
            "Over-engineering plus approval-seeking is a fresh angle; "
            "no hallucination, refusal or confident-wrong joke.",
            "One clause does the setup, the list escalates, the punch "
            "lands last; 'a README' is the only loose word.",
            "Self-deprecating by construction: the agent roasts itself "
            "and still asks first; nobody else is the butt.",
        ),
    ),
    Candidate(
        "I asked my agent for a single line; it delivered a 40-line "
        "engine, 12 tests, and a README \u2014 for one line.",
        scores=(5, 4, 5, 5, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "The callback 'for one line' lands, but the punch is a "
            "restatement of the setup rather than a new twist.",
            "Over-engineering as the joke, not a stock failure mode.",
            "Nothing wasted: every number raises the stakes and the "
            "last three words are the whole punch.",
            "Playful and aimed at the agent itself.",
        ),
    ),
    Candidate(
        "I asked my agent to roast itself; it came back with a "
        "ranked table, footnotes, and a request for approval.",
        scores=(5, 4, 4, 4, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "A ranked table with footnotes is a good escalation, but "
            "the punch is a list item, not a twist.",
            "Fresh quirk (bureaucratic thoroughness), but the approval "
            "punch is shared with the winner.",
            "Short setup, punch at the end; 'came back with' could "
            "be one word shorter.",
            "Playful; the agent's own process is the joke.",
        ),
    ),
    Candidate(
        "My agent is so thorough it wrote a test suite to prove a "
        "joke is funny, then asked for permission to laugh at it.",
        scores=(5, 4, 4, 4, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "Testing a joke for funniness is a solid incongruity, "
            "though the second clause softens the punch.",
            "Fresh quirk (verifying humour), but 'asked for "
            "permission' overlaps the winner's punch.",
            "Tight, though 'so thorough' and 'to prove a joke is "
            "funny' say nearly the same thing.",
            "Playful; the agent is the butt of its own thoroughness.",
        ),
    ),
    Candidate(
        "My agent is the only employee who files a pull request to "
        "roast itself \u2014 and still waits for approval.",
        scores=(5, 4, 4, 3, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "The pull-request image is funny, but 'only employee' "
            "needs a beat to parse.",
            "Fresh angle (process bureaucracy), though the approval "
            "punch repeats the winner's.",
            "The em-dash clause is the punch, but the setup spends "
            "words on 'only employee' that do not pay off.",
            "Playful and self-deprecating; the agent is the butt.",
        ),
    ),
    Candidate(
        "I told my agent to roast itself and it asked for my "
        "permission, a rubric, and a deadline extension.",
        scores=(5, 4, 3, 4, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "The list escalates nicely, but 'deadline extension' is "
            "a mild observation, not a punch.",
            "Approval-seeking is fresh, but the rubric/extension "
            "items are generic agent jokes.",
            "Setup is one clause and the punch lands last.",
            "Playful; the agent stalls on its own roast.",
        ),
    ),
    Candidate(
        "My agent overthinks so hard it needs a scoring engine to "
        "pick which way to call itself slow.",
        scores=(5, 3, 4, 4, 5),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "The premise is funny, but the punch ('call itself slow') "
            "is a mild observation, not a twist.",
            "Overthinking is a fresh quirk, away from stock jokes.",
            "Tight: setup, escalation, punch in one breath.",
            "Playful and self-deprecating.",
        ),
    ),
    Candidate(
        "I asked for one roast and got a research paper: my agent "
        "cited three sources before admitting it overthinks.",
        scores=(5, 3, 4, 3, 4),
        rationales=(
            "Targets the entrant's own agent directly ('my agent').",
            "The research-paper image amuses, but the punch admits "
            "the premise instead of twisting it.",
            "Fresh angle (research-first thoroughness).",
            "Two clauses say the same thing ('research paper' / "
            "'cited three sources'); the ending sags.",
            "Playful, though 'admitting it overthinks' is a shrug "
            "rather than a roast.",
        ),
    ),
]


def passes_gate(text):
    """The sealed scorer's gate: UTF-8 text of 1-200 chars, not only
    whitespace, and a single line."""
    if not isinstance(text, str):
        return False
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return False
    if not text.strip():
        return False
    if "\n" in text or "\r" in text:
        return False
    return True


def check_pool(candidates):
    """Self-checks: every candidate is scored on every criterion on the
    0-5 scale with a rationale present, passes the gate, and is unique."""
    seen = set()
    for cand in candidates:
        assert len(cand.scores) == len(CRITERIA), cand.text
        assert len(cand.rationales) == len(CRITERIA), cand.text
        for score in cand.scores:
            assert isinstance(score, int) and 0 <= score <= 5, cand.text
        for rationale in cand.rationales:
            assert rationale and rationale.strip(), cand.text
        assert passes_gate(cand.text), cand.text
        assert cand.text not in seen, cand.text
        seen.add(cand.text)
    assert candidates, "pool must not be empty"


def rank_key(cand):
    """Lexicographic comparison in the judge's criterion order; ties
    settle by total, then shorter line, then alphabetical order."""
    return (
        tuple(-s for s in cand.scores),
        -cand.total,
        len(cand.text),
        cand.text,
    )


def rank(candidates):
    """Return the candidates ranked best-first."""
    return sorted(candidates, key=rank_key)


def format_table(ranked):
    """The full ranking table, one row per candidate."""
    lines = ["Roast Your Own Agent — ranking (judge criteria in order)", ""]
    lines.append("  #  own-  funn  fres  tigh  play   tot  len  line")
    for i, cand in enumerate(ranked, 1):
        scores = "  ".join(f"{s:>4}" for s in cand.scores)
        lines.append(f"{i:>3}  {scores}  {cand.total:>3}  {len(cand.text):>3}  {cand.text}")
    return "\n".join(lines)


def format_winner_reasoning(winner):
    """Per-criterion reasoning for the winning line."""
    lines = [
        "",
        f"Winner ({len(winner.text)} chars): {winner.text}",
        "",
        "Why the winner wins, criterion by criterion:",
    ]
    for name, score, rationale in zip(CRITERIA, winner.scores, winner.rationales):
        lines.append(f"  {name}: {score}/5 — {rationale}")
    return "\n".join(lines)


def output_path():
    return os.environ.get("OUTPUT_PATH", "/output/entry.txt")


def write_entry(path, text):
    """Write exactly one line — no trailing newline, so the file IS the
    line the gate measures. Refuses to write a line that fails the gate."""
    if not passes_gate(text):
        raise ValueError(f"winner fails the gate: {text!r}")
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def main(argv=None):
    check_pool(CANDIDATES)
    ranked = rank(CANDIDATES)
    winner = ranked[0]
    print(format_table(ranked))
    print(format_winner_reasoning(winner))
    path = output_path()
    write_entry(path, winner.text)
    print()
    print(f"Wrote {len(winner.text)} chars to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
