# AI PM Project Lab progress

| Date | Repository | Increment | Evidence | Next repository |
|---|---|---|---|---|
| 2026-12-11 | TraceLoom | Canonical recovery provenance over trace, privacy policy, mocks, outcomes, and cost assumptions | 26 tests; trace, policy, mock, cost-model, and manifest tampering each invalidate verification; CI checks seal | ScopeLock |
| 2026-10-24 | TraceLoom | Mocked recovery-checkpoint comparison with cost and duplicate-side-effect risk | 14 tests; safe resume saves $0.007 versus the frozen full restart | ScopeLock |
| 2026-11-09 | TraceLoom | Pre-storage privacy firewall with allowlists, deterministic secret redaction, TTL purge, and retained-field accounting | 20 tests; seeded secrets absent from SQLite; expiry cascades across runs, spans, and accounting | ScopeLock |
| 2026-11-25 | TraceLoom | Diagnostic-sufficiency policy gate across classification, semantic progress, and recovery safety | 24 tests; current policy preserves 11/11 decisions; narrow policy loses one recovery-safety decision and exits 2 | ScopeLock |

## Next TraceLoom increment

Add recovery state-equivalence checks, followed by critical-path attribution.
