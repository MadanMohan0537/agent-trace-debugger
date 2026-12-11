# TraceLoom

[![CI](https://github.com/MadanMohan0537/agent-trace-debugger/actions/workflows/ci.yml/badge.svg)](https://github.com/MadanMohan0537/agent-trace-debugger/actions/workflows/ci.yml)

TraceLoom turns multi-step agent logs into privacy-filtered, replayable timelines, failure classifications, cost-per-success rollups, and progress-aware loop alerts. It is local, deterministic, dependency-free, and designed to show why a run failed—not just that it failed.

> **Project Lab traceability:** catalog project 05, originally “Agent Observability Console.” TraceLoom is the product name; this metadata prevents the renamed idea from being built twice.

## Problem

Agent logs are usually a wall of prompts and tool results. Operators cannot quickly locate the broken step, distinguish expensive success from cheap failure, or catch a loop whose actions keep changing. TraceLoom stores normalized spans and applies a small, auditable failure taxonomy plus an explicit milestone model.

## Implemented scope

- Span schema for plans, model calls, tool calls, results, timings, tokens, cost, status, inputs, outputs, and milestones.
- SQLite trace store with deterministic replacement and ordered replay.
- Six useful failure classes: wrong tool, bad arguments, loop, timeout, refusal, and silent wrong answer, plus `unknown`.
- Per-run timeline data and a standalone HTML console report.
- Rollups for success rate, failure mix, token use, total cost, classification coverage, and **cost per successful task**.
- **P1 semantic-progress watchdog:** flags action windows with no milestone changes, even when tools differ.
- **P2 recovery checkpoint experiment:** evaluates mocked resume points, recovery cost, and repeated non-idempotent side effects against a full restart.
- **Trace privacy firewall:** applies top-level field allowlists, recursive structured secret and email redaction, deterministic TTL expiry, and retained-field accounting before SQLite writes.
- **Diagnostic-sufficiency canary:** gates privacy-policy changes on preserved failure classifications, semantic-progress alerts, and recovery-safety decisions with an explicit loss budget.
- **Checkpoint provenance seal:** canonically hashes the complete source trace, privacy allowlists and detector version, mocked recovery attempts and outcomes, and cost assumptions into every recommendation.
- Frozen comparison against repeated-tool detection with recall and false-alert denominators.
- Five synthetic traces covering success, semantic looping, timeout, refusal, and benign repeated search.

Live OpenTelemetry ingestion, active checkpoint execution, a hosted UI, auto-clustering, authentication, and production-grade data-loss prevention are planned—not implemented.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
traceloom demo --db traceloom.db --json report.json --html report.html
open report.html
```

Apply a reproducible retention window and purge against an injected clock:

```bash
traceloom demo --db traceloom.db --json report.json --html report.html \
  --now-ms 1000000 --ttl-ms 86400000
traceloom purge --db traceloom.db --now-ms 87400000
```

The explicit clock makes retention tests deterministic. Production adapters should supply a trusted wall clock rather than accepting caller-selected time.

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

Gate the current privacy policy against the frozen diagnostic fixtures:

```bash
traceloom policy-canary --output policy-canary.json
```

The command returns `0` when decision loss is within budget and `2` when the
policy is rejected. For example, removing side-effect and idempotency fields is
rejected under the default zero-loss budget:

```bash
traceloom policy-canary \
  --input-fields query --output-fields result \
  --output rejected-policy.json
```

No API key, network connection, model download, or paid service is required.

## Architecture

```mermaid
flowchart TD
    A["Instrumented agent"] --> B["Normalized spans"]
    B --> C["SQLite trace store"]
    C --> D["Timeline replay"]
    C --> E["Failure classifier"]
    C --> F["Progress watchdog"]
    C --> H["Mocked recovery experiment"]
    B --> I["Privacy firewall"]
    I --> C
    I --> J["Diagnostic sufficiency gate"]
    E --> G["Cost + failure rollups"]
    F --> G
    H --> G
```

Every replay uses recorded tool inputs and outputs; it does not rerun side effects. This keeps the MVP safe and reproducible.

Recovery attempts are stricter: every replay span must declare
output.simulation=true. TraceLoom rejects unmarked results, requires a
full-restart comparator, and excludes checkpoints that would repeat a
non-idempotent tool from active-replay recommendations.

Every recovery report also carries component digests plus a final SHA-256 seal.
`verify_checkpoint_provenance` recomputes the manifest from the supplied inputs;
changing the trace, policy, mock outcome, replay cost, or declared cost model
invalidates the recommendation's prior seal.

## Privacy boundary

`TraceStore.ingest` sanitizes each run before opening its write transaction. Unknown top-level input/output fields are dropped; permitted structures are recursively inspected for sensitive key names and for email, bearer-token, and common secret-assignment patterns. Only the sanitized copy reaches SQLite. Per-run accounting records total, retained, dropped, and redacted field counts, and the JSON/HTML report surfaces the aggregate retention rate.

TTL expiry is opt-in. A run with a TTL receives an absolute expiration time, and `traceloom purge` deletes the run, its spans, and its privacy accounting in one transaction. Runs without a TTL remain until explicitly managed.

## Diagnostic-sufficiency canary

Privacy minimization can silently remove evidence needed to diagnose or safely
recover a run. The canary compares pre- and post-sanitization decisions for:

- failure classification on five labeled traces;
- semantic-progress watchdog output on the same traces; and
- the recovery recommendation plus every checkpoint's safety eligibility.

The default policy preserves all 11 frozen decisions. A deliberately narrowed
policy that keeps only `query` and `result` loses one decision: `after-lookup`
is incorrectly treated as safe because its non-idempotent reservation metadata
was removed. The zero-loss gate rejects that policy. This is a deterministic
contract test, not proof that the fixtures cover production payloads.

## Failure taxonomy

| Class | Detection signal | Important limitation |
|---|---|---|
| Wrong tool | Span status from instrumentation | Requires the host to validate tool choice |
| Bad arguments | Tool validation status | Schema correctness is not semantic correctness |
| Infinite loop | No milestones across an action window | Exploration can be useful; grace periods are task-specific |
| Timeout | Explicit timeout status | Does not identify the underlying service cause |
| Refusal | Explicit refusal status | Appropriate refusals should not be treated as product defects |
| Silent wrong answer | Failed run with otherwise successful spans | Requires an external task-success label |

## P1 experiment

The frozen fixtures include an agent that calls `lookup`, `reroute`, `notify`, and `replan` without reaching a new milestone. A repeated-tool detector misses it because every action differs. The semantic watchdog catches it. A separate successful run repeats `search` three times but reaches a source milestone; the semantic watchdog does not alert, while the naive detector does.

The report records true positives, false positives, false negatives, recall, and false-alert rate for both methods. Five fixtures demonstrate mechanics; they are not evidence of production accuracy.

## P2 recovery experiment

The frozen shipment fixture fails while notifying a customer after a
non-idempotent slot reservation. Three mocked strategies recover the same task:

| Strategy | Mocked cost | Duplicate-side-effect risk | Recommendation eligible |
|---|---:|---|---|
| Full restart | $0.010 | Repeats reservation | No |
| Resume after lookup | $0.007 | Repeats reservation | No |
| Resume after reservation | $0.003 | None detected; notification has an idempotency key | Yes |

The report recommends after-reservation and records $0.007 synthetic cost
savings relative to a full restart. These numbers demonstrate decision logic;
they are not vendor prices or evidence that live recovery is safe.

The same report binds the failed trace, default privacy allowlists and detector
version, all three mocked attempts, and USD synthetic-fixture cost assumptions
to a canonical provenance seal. Regression tests independently change each
input class and assert that verification fails. The hash proves artifact
identity and detects change; it does not prove the mocks, metadata, or costs are
true.

## Metrics

Cost per run can reward systems that fail cheaply. TraceLoom instead makes cost per successful task the headline metric:

\[
\text{cost per success}=\frac{\sum \text{span cost across all runs}}{\text{successful tasks}}
\]

When there are no successes the value is `null`, not zero.

## Limitations

- The fixture prices are synthetic and must not be interpreted as vendor pricing.
- Failure classification is deterministic and only as reliable as span statuses and task-success labels.
- Milestones must be defined by the instrumented task; missing instrumentation can create false alerts.
- The default three-action window and one-action grace period are examples, not calibrated production thresholds.
- SQLite fits a single-node portfolio MVP, not high-volume distributed ingestion.
- Redaction is deterministic pattern matching, not a complete DLP system. Encoded, obfuscated, domain-specific, or image secrets may pass through.
- Allowlists can remove evidence needed for diagnosis; retained-field rate measures volume, not diagnostic usefulness.
- TTL deletion occurs only when `purge` runs; there is no background scheduler in this local MVP.
- Existing databases created before this feature are migrated structurally, but previously stored raw rows are not retroactively sanitized.
- The sufficiency canary covers 11 decisions on authored fixtures. A pass does not establish production diagnostic accuracy, and new payload-dependent diagnostics need new fixtures.
- The configurable loss budget is a governance choice. Raising it can knowingly admit degraded diagnostics and should require review outside this local MVP.
- The HTML report is static and unauthenticated. Do not expose it to the internet with real traces.
- Replay is inspection of recorded results, not execution; active checkpoint recovery remains planned.
- Recovery outcomes are supplied by mocked fixtures; they do not predict live tool behavior.
- Side-effect safety depends on accurate side_effect and idempotent metadata. Missing or dishonest instrumentation invalidates the recommendation.
- The experiment does not verify downstream state equivalence after recovery.
- Provenance uses an ordinary SHA-256 digest, not a signature. It provides change detection but no author identity, trusted timestamp, key custody, or tamper-proof storage.

## Repository map

```text
traceloom/
  models.py       trace contracts
  store.py        SQLite ingestion and replay
  classifier.py   failure taxonomy
  watchdog.py     semantic and repeated-tool detectors
  recovery.py     mocked checkpoint evaluation and restart comparison
  provenance.py   canonical recovery-input digests and seal verification
  privacy.py      allowlists, structured redaction, and accounting
  sufficiency.py  pre/post-policy diagnostic decision gate
  metrics.py      cost and watchdog experiment rollups
  fixtures.py     reproducible synthetic runs
  report.py       JSON and HTML console output
tests/             behavior and integration tests
docs/              architecture and rigorous backlog
```

## Roadmap

See [docs/BACKLOG.md](docs/BACKLOG.md) for prioritized features with their user problem, behavior, dependencies, success test, and tradeoffs. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) describes data boundaries and production hardening.

## License

MIT


