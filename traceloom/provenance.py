"""Canonical provenance seals for mocked recovery recommendations."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import TYPE_CHECKING

from .models import Run
from .privacy import PrivacyPolicy

if TYPE_CHECKING:
    from .recovery import RecoveryAttempt


DEFAULT_COST_ASSUMPTIONS = {
    "currency": "USD",
    "source": "synthetic-fixture",
    "rounding_decimals": 6,
}


def _digest(value: object) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _trace_payload(run: Run) -> dict:
    return {
        "run_id": run.run_id,
        "task": run.task,
        "success": run.success,
        "expected_failure": run.expected_failure,
        "spans": [span.to_dict() for span in run.spans],
    }


def _attempt_payload(attempts: list[RecoveryAttempt]) -> list[dict]:
    return [
        {
            "name": attempt.name,
            "checkpoint_sequence": attempt.checkpoint_sequence,
            "recovered": attempt.recovered,
            "replay": [span.to_dict() for span in attempt.replay],
        }
        for attempt in attempts
    ]


def build_checkpoint_provenance(
    run: Run,
    attempts: list[RecoveryAttempt],
    policy: PrivacyPolicy = PrivacyPolicy(),
    cost_assumptions: dict | None = None,
) -> dict:
    """Bind every declared recovery-decision input to a canonical SHA-256 seal."""
    costs = DEFAULT_COST_ASSUMPTIONS if cost_assumptions is None else cost_assumptions
    if not isinstance(costs, dict) or not costs:
        raise ValueError("cost assumptions must be a nonempty mapping")
    policy_payload = {
        "input_allowlist": list(policy.input_allowlist),
        "output_allowlist": list(policy.output_allowlist),
        "detector_version": "structured-redaction-v1",
    }
    manifest = {
        "schema_version": 1,
        "algorithm": "traceloom-recovery-v1",
        "source_trace_sha256": _digest(_trace_payload(run)),
        "privacy_policy_sha256": _digest(policy_payload),
        "recovery_mocks_sha256": _digest(_attempt_payload(attempts)),
        "cost_assumptions_sha256": _digest(costs),
    }
    manifest["seal_sha256"] = _digest(manifest)
    return manifest


def verify_checkpoint_provenance(
    provenance: dict,
    run: Run,
    attempts: list[RecoveryAttempt],
    policy: PrivacyPolicy = PrivacyPolicy(),
    cost_assumptions: dict | None = None,
) -> bool:
    """Return false if the seal or any supplied decision input has changed."""
    if not isinstance(provenance, dict):
        return False
    expected = build_checkpoint_provenance(run, attempts, policy, cost_assumptions)
    if set(provenance) != set(expected):
        return False
    return all(
        isinstance(provenance[key], type(value))
        and hmac.compare_digest(str(provenance[key]), str(value))
        for key, value in expected.items()
    )
