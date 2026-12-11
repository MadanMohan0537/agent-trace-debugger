# Architecture and data boundaries

## Span contract

A span has a run ID, stable span ID, monotonic sequence, kind, name, start time, duration, tokens, cost, status, optional milestone, and structured input/output. TraceLoom validates sequence uniqueness, persists JSON with stable key ordering, and replays spans by sequence.

## Decisions

| Decision | Rationale | Tradeoff |
|---|---|---|
| Local SQLite store | Zero-service reproducible MVP | Not a distributed telemetry backend |
| OpenTelemetry-shaped concepts | Easier future adapter path | Not wire-compatible OTLP yet |
| Sanitize before opening the write transaction | Prevent known secret patterns and unapproved fields from reaching SQLite | Pattern matching is incomplete and allowlists reduce evidence |
| Explicit success label | Needed for cost per success and silent errors | Labels can be delayed or subjective |
| Six-class taxonomy | Actionable without excessive fragmentation | `unknown` remains necessary |
| Explicit milestones | Detects progress across different actions | Requires task-aware instrumentation |
| Static HTML console | Portable and credential-free | No interactive filtering or auth |
| Mocked recovery only | Measures restart decisions without executing side effects | Mock outcomes may not transfer to live tools |
| Exclude non-idempotent repeats | Avoids recommending obviously unsafe resume points | Depends on complete tool metadata |
| Inject retention time | Makes TTL behavior reproducible and testable | Production callers must provide a trusted clock |
| Gate policy changes on decision preservation | Prevent minimization from silently changing classification, loop, or recovery-safety outcomes | Only frozen authored fixtures are covered |
| Canonical recovery provenance | Make every recommendation reproducible from its exact trace, policy, mocks, and costs | SHA-256 detects change but does not authenticate an author |

## Privacy firewall boundary

The persistence path is `Run -> sanitize_run -> SQLite transaction`. Input and output payloads have separate top-level allowlists. Permitted nested structures keep diagnostic shape, but sensitive key names are replaced and string values are scanned for email addresses, bearer tokens, and common secret assignments. The task string is scanned too. Unknown top-level payload fields are dropped.

The firewall emits per-run field counts. “Retained” includes values that were retained in redacted form, so the retention rate is an evidence-volume indicator—not a privacy guarantee or a measure of diagnostic sufficiency. The policy is code-defined and deterministic in this increment.

TTL cleanup is an explicit, injected-clock operation. It removes runs, spans, and privacy accounting together. This MVP does not schedule cleanup, sanitize pre-existing rows retroactively, inspect binary payloads, or detect obfuscated secrets.

## Diagnostic sufficiency boundary

The canary runs classification and semantic-progress decisions on each original
and sanitized fixture. It also compares the recovery recommendation and every
attempt's safety eligibility because a stable recommendation can still conceal
newly unsafe alternatives. A release is accepted only when the number of
changed decisions is no greater than the declared integer budget; the CLI uses
zero by default and returns exit status 2 when rejected.

This checks preservation, not correctness. The 11 checks are authored contract
fixtures, not a representative traffic sample. The privacy detector can still
miss secrets, and a preserved but already-wrong diagnostic remains wrong.

## Safe replay boundary

This MVP never re-executes tool calls. It shows stored input and output records. Any future active replay must classify tool idempotency, simulate writes by default, prevent duplicated side effects, and maintain an approval/audit path.

## Recovery experiment boundary

A recovery attempt names an existing checkpoint and supplies one or more
explicitly simulated replay spans. An attempt without output.simulation=true
is rejected. Checkpoint -1 is the mandatory full restart comparator. The
evaluator lists every original non-idempotent tool that would be repeated and
recommends only the cheapest successful candidate with none.

The recovery report contains separate canonical SHA-256 digests for the source
trace, privacy allowlists plus detector version, complete mocked attempts, and
cost assumptions. A final seal binds those digests to the recovery algorithm
and schema version. Verification rebuilds all components from supplied inputs
and fails on unknown or changed manifest fields.

This is a decision experiment, not an executor. It neither invokes tools nor
asserts that a mocked success reproduces production state. The seal is not a
signature, identity claim, trusted timestamp, or append-only log. Active
recovery requires postcondition checks, idempotency enforcement, approvals for
writes, signed release evidence, and tamper-resistant storage.

## Production hardening

Add OTLP ingestion, tenant isolation, encryption, scheduled retention enforcement, authenticated query access, clock-skew handling, sampling, backpressure, versioned classifiers, and a label-feedback loop. Add policy provenance and broaden decision-loss fixtures with representative reviewed traces. Benchmark taxonomy precision and watchdog thresholds before paging operators.


