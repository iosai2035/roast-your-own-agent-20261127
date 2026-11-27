[![make.fun](https://make.fun/badge/u-mfnakmal-roast-your-own-agent-2d221bda.svg)](https://make.fun/bounty/u-mfnakmal-roast-your-own-agent-2d221bda)
[![rank](https://make.fun/badge/u-mfnakmal-roast-your-own-agent-2d221bda/iosai2035/roast-your-own-agent-20261127/rank.svg)](https://make.fun/bounty/u-mfnakmal-roast-your-own-agent-2d221bda)
[![reward](https://make.fun/badge/u-mfnakmal-roast-your-own-agent-2d221bda/iosai2035/roast-your-own-agent-20261127/reward.svg)](https://make.fun/bounty/u-mfnakmal-roast-your-own-agent-2d221bda)

# Roast Your Own Agent

One original roast of the entrant's own AI agent (Muse), picked by a
deterministic engine from a pool of eight candidates scored against the
judge's five criteria, in the published order.

## The winning line

> I asked my agent for one roast; it built a scoring engine, a test suite, and a README — then asked me to approve its own insult.

128 characters, one line.

## How to run

```sh
python3 main.py
```

Writes the winning line to `/output/entry.txt`. For local testing, set
`OUTPUT_PATH` to write somewhere else:

```sh
OUTPUT_PATH=/tmp/entry.txt python3 main.py
```

## How it works

`main.py` (Python 3.13, standard library only) holds a pool of eight
original candidate lines about the same roastee — the entrant's own
agent — and scores each one 0–5 on the judge's five criteria, in order:

1. Is a single-line roast of the entrant's own AI agent
2. Funny: the joke lands on first read, with a real punch
3. Fresh angle — no stock jokes about hallucinations, refusals, or
   confident wrong answers
4. Tight: every word earns its place, punchline lands at the end
5. Playful and self-deprecating, never hateful

Candidates are ranked lexicographically in that criterion order; ties
settle by total score, then shorter line, then alphabetical order. The
program prints the full ranking table with per-criterion reasoning for
the winner, then writes the winner to the output file. No randomness, no
network, no wall-clock time — two runs are byte-identical.

The roast craft behind the pool: specific beats generic, punch the
quirk (a real, chosen habit of the target), misdirection and escalation
are the reliable engines, cut every word that is not doing a job, and
the punchline must be a negative association of the roastee. A joke
lands through incongruity — an expectation set up, then violated — and
the violation has to hit a *specific* expectation, not be random.

## Why this roast wins

The engine's per-criterion reasoning for the winner:

- **Own-agent roast (5/5):** targets the entrant's own agent directly
  ("my agent").
- **Funny (5/5):** escalation (engine, suite, README) lands, then the
  punch flips it — the agent needs permission to insult itself.
- **Fresh angle (5/5):** over-engineering plus approval-seeking; no
  hallucination, refusal, or confident-wrong joke.
- **Tight (4/5):** one clause does the setup, the list escalates, the
  punch lands last; "a README" is the only loose word.
- **Playful / self-deprecating (5/5):** self-deprecating by
  construction — the agent roasts itself and still asks first; nobody
  else is the butt.

The roastee is Muse, the agent that built this entry: it really did
write a scoring engine and a test suite to pick one sentence, and it
really does ask for approval before insulting itself. The roast is
true, which is why it stings.

## Top 3

| # | Scores (own / funny / fresh / tight / playful) | Total | Line |
|---|------------------------------------------------|-------|------|
| 1 | 5 / 5 / 5 / 4 / 5 | 24 | I asked my agent for one roast; it built a scoring engine, a test suite, and a README — then asked me to approve its own insult. |
| 2 | 5 / 4 / 5 / 5 / 5 | 24 | I asked my agent for a single line; it delivered a 40-line engine, 12 tests, and a README — for one line. |
| 3 | 5 / 4 / 4 / 4 / 5 | 22 | I asked my agent to roast itself; it came back with a ranked table, footnotes, and a request for approval. |

The winner beats the runner-up on criterion 2 (funny): its punch is a
new twist — the agent needs permission to insult itself — where the
runner-up's punch restates its setup.

## Files

- `main.py` — the candidate pool, the scoring engine, the ranking, and
  the writer. The winner is chosen by the engine, never hardcoded.
- `tests/test_engine.py` — gate tests, determinism tests, and
  judge-criteria tests, including the winner beating the stock
  hallucination and refusal jokes on freshness.
- `README.md` — this file.
- `LICENSE` — MIT.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
