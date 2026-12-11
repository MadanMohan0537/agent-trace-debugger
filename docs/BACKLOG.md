# Rigorous feature backlog

P1 semantic progress monitoring, P2 simulated recovery, the privacy firewall,
diagnostic-sufficiency canary, and checkpoint provenance seal are implemented.
The remaining items are proposals, not completed functionality.

| Priority | Feature | Concrete user problem | Intended behavior | Dependencies | Success test | Risks and tradeoffs |
|---|---|---|---|---|---|---|
| P1 shipped | Semantic progress watchdog | Changing actions can loop without triggering repeated-tool rules | Track task milestones and flag bounded action windows with no change | Milestone contract, labeled scripted traces | Higher loop recall than repeated-tool detection without higher false alerts on frozen fixtures | Useful exploration may look stagnant; support task grace periods |
| P2 shipped | Recovery checkpoint experiment | Debuggers cannot tell which restart point is worth trying | Compare explicitly mocked checkpoint resumes with a full restart; report cost and repeated non-idempotent spans | Recorded trace, simulation marker, idempotency metadata, cost model | Frozen task recovers from the safe checkpoint for $0.007 less than restart and rejects two unsafe candidates | Mock success may not transfer; metadata can be wrong; no live execution |
| P2 shipped | Trace privacy firewall | Raw prompts and tool results may expose secrets | Apply allowlists, structured redaction, TTLs, and retained-field accounting before storage | Data classification policy, deterministic purge command | Seeded email, bearer token, API key, password, and dropped fields never reach SQLite; expired traces and accounting disappear | Pattern rules miss encoded or domain-specific secrets; purge is not scheduled |
| P2 | Taxonomy calibration queue | Rules silently misclassify failures | Sample runs by uncertainty and impact for blinded reviewer labels | Reviewer workflow, versioned classifier | Improve macro precision on a held-out labeled trace set | Reviewer disagreement may make labels unstable |
| P3 | Critical-path attribution | Total latency does not reveal which parallel branch delayed completion | Reconstruct dependency graph and identify critical-path spans | Parent/link span IDs, clock normalization | Identify the seeded blocking branch in parallel fixtures | Bad clocks and missing links distort attribution |
| P3 | Spend-blast-radius alert | A failing agent can burn budget before success rate moves | Forecast remaining run cost and stop within a task-level budget policy | Streaming spans, policy engine | Halt seeded runaway traces before the declared cap with measured false stops | Early stopping may abort recoverable runs |
| P3 | Counterfactual fix recommender | Operators know the failure class but not the cheapest fix | Replay prompt, schema, or model configuration changes against frozen traces | Versioned configurations, recovery harness | Recommended fix wins on recovery cost in held-out scripted incidents | Offline replay may not transfer to live tools |
| P3 | Recovery state-equivalence check | A resumed task may report success with different downstream state | Compare declared postconditions and state snapshots across restart and resume | Domain invariants, normalized snapshots | Seeded partial-recovery fixture is rejected despite a successful final response | Snapshot scope may miss hidden state |
| P3 shipped | Checkpoint provenance seal | Operators cannot prove which trace and mock set produced a recommendation | Canonically hash the source trace, privacy policy and detector version, complete mocks and outcomes, and cost assumptions into the report; provide verification | Canonical JSON serialization, recovery fixture | Independent changes to trace, policy, mock outcome, replay cost/model, or manifest invalidate the prior seal | Hashes detect change but prove neither correctness nor signer identity |
| P3 | Novel failure clustering | The fixed taxonomy hides emerging modes inside `unknown` | Cluster redacted unknown traces and require reviewer naming before taxonomy changes | Embeddings or feature vectors, privacy firewall | Seeded novel family forms a stable cluster without splitting known classes | Clusters may reflect wording rather than cause |
| P4 | SLO budget by task class | One global threshold penalizes complex tasks | Configure success, latency, and cost budgets by versioned task class | Task classifier, policy registry | Frozen tasks are judged only against their declared class | Misclassification can hide regressions |
| P2 shipped | Diagnostic sufficiency canary | A strict allowlist can make a trace safe but useless | Compare classification, watchdog, recovery recommendation, and checkpoint safety before/after sanitization; exit nonzero above an explicit loss budget | Versioned policy, five labeled traces, recovery fixture | Default policy preserves 11/11 decisions; a narrow policy is rejected after losing recovery-safety evidence | Frozen fixtures may not represent production payloads; a permissive budget can admit degradation |
| P3 | Retroactive privacy migration | Databases created before the firewall can retain raw payloads | Rewrite old rows through a versioned policy with dry-run counts and backup instructions | Schema versioning, migration journal | Seeded legacy secret disappears without changing run/span identity | Rewrites can destroy evidence and require careful backup policy |
| P3 | Policy provenance seal | Operators cannot prove which privacy policy produced a report | Hash canonical policy, detector version, and accounting into report metadata | Canonical serialization, version registry | Changing an allowlist or detector invalidates the prior digest | Identity does not prove policy quality |

## Next slice

Build a recovery state-equivalence check next so a successful mocked resume is
rejected when declared downstream postconditions differ. Then add critical-path
attribution for parallel spans.


