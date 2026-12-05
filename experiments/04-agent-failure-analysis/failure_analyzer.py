"""Experiment 004: classify structured failures in deterministic execution traces.

The analyzer uses explicit error-type identifiers. It deliberately does not
guess a root cause from free-text messages.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path


CATEGORY_POLICIES = {
    "timeout": {
        "retryable": True,
        "severity": "warning",
        "recommended_action": (
            "Check the operation outcome and idempotency before retrying; "
            "use a bounded retry policy with backoff."
        ),
    },
    "transient": {
        "retryable": True,
        "severity": "warning",
        "recommended_action": (
            "Retry only within a finite budget, with backoff and an "
            "idempotency safeguard where required."
        ),
    },
    "rate_limit": {
        "retryable": True,
        "severity": "warning",
        "recommended_action": (
            "Respect Retry-After when available and apply bounded backoff; "
            "do not retry in a tight loop."
        ),
    },
    "validation": {
        "retryable": False,
        "severity": "error",
        "recommended_action": (
            "Correct the input or tool arguments before another attempt; "
            "repeating the same request is unlikely to help."
        ),
    },
    "authentication": {
        "retryable": False,
        "severity": "critical",
        "recommended_action": (
            "Verify credential validity and refresh credentials through a "
            "secure flow; never expose secrets in logs."
        ),
    },
    "permission": {
        "retryable": False,
        "severity": "critical",
        "recommended_action": (
            "Check the caller's identity, granted scopes, and access policy "
            "before trying again."
        ),
    },
    "not_found": {
        "retryable": False,
        "severity": "error",
        "recommended_action": (
            "Verify the resource identifier and whether the resource is "
            "expected to exist."
        ),
    },
    "conflict": {
        "retryable": False,
        "severity": "warning",
        "recommended_action": (
            "Re-read the current resource state and resolve the conflict "
            "before considering another write."
        ),
    },
    "unknown": {
        "retryable": False,
        "severity": "unknown",
        "recommended_action": (
            "Inspect a sanitized trace and classify the error explicitly; "
            "do not automatically retry an unknown failure."
        ),
    },
}


ERROR_TYPE_CATEGORIES = {
    # Timeouts
    "timeout": "timeout",
    "timeouterror": "timeout",
    "readtimeout": "timeout",
    "connecttimeout": "timeout",
    "connecttimeouterror": "timeout",
    # Transient service/network errors
    "connectionerror": "transient",
    "connectionreseterror": "transient",
    "temporarytoolerror": "transient",
    "serviceunavailable": "transient",
    "internalservererror": "transient",
    "badgateway": "transient",
    "502": "transient",
    "503": "transient",
    "500": "transient",
    "504": "timeout",
    "http502": "transient",
    "http503": "transient",
    "http500": "transient",
    "http504": "timeout",
    # Rate limiting
    "ratelimit": "rate_limit",
    "ratelimiterror": "rate_limit",
    "toomanyrequests": "rate_limit",
    "429": "rate_limit",
    "http429": "rate_limit",
    # Client/input problems
    "validationerror": "validation",
    "toolcontracterror": "validation",
    "valueerror": "validation",
    "invalidargument": "validation",
    "badrequest": "validation",
    "400": "validation",
    "http400": "validation",
    # Identity and access
    "authenticationerror": "authentication",
    "unauthorized": "authentication",
    "401": "authentication",
    "http401": "authentication",
    "permissionerror": "permission",
    "forbidden": "permission",
    "403": "permission",
    "http403": "permission",
    # Resource/state problems
    "notfound": "not_found",
    "notfounderror": "not_found",
    "toolnotfounderror": "not_found",
    "404": "not_found",
    "http404": "not_found",
    "conflict": "conflict",
    "conflicterror": "conflict",
    "409": "conflict",
    "http409": "conflict",
}


REQUIRED_EVENT_FIELDS = {"run_id", "tool", "attempt", "status"}


def _normalize_error_type(error_type):
    """Normalize an error identifier for exact alias lookup."""
    if not isinstance(error_type, str) or not error_type.strip():
        raise ValueError("error_type must be a non-empty string")
    return re.sub(r"[^a-z0-9]", "", error_type.lower())


def classify_failure(error_type):
    """Classify an explicit error type and return conservative retry guidance.

    Free-text error messages are intentionally not accepted as classification
    input. Unknown identifiers default to non-retryable.
    """
    normalized = _normalize_error_type(error_type)
    category = ERROR_TYPE_CATEGORIES.get(normalized, "unknown")
    policy = CATEGORY_POLICIES[category]
    return {
        "error_type": error_type,
        "category": category,
        "retryable": policy["retryable"],
        "severity": policy["severity"],
        "recommended_action": policy["recommended_action"],
    }


def validate_trace(events):
    """Validate the complete trace before aggregation begins.

    Each run represents one logical tool operation. Its attempts must be
    recorded in order, starting at 1, and no event may follow a success event.
    """
    if not isinstance(events, list):
        raise ValueError("Trace must be provided as a list")

    run_state = {}

    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise ValueError(f"Event {index} must be a dictionary")

        missing = REQUIRED_EVENT_FIELDS - event.keys()
        if missing:
            raise ValueError(
                f"Event {index} is missing fields: {sorted(missing)}"
            )

        run_id = event["run_id"]
        tool = event["tool"]
        attempt = event["attempt"]
        status = event["status"]

        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError(f"Event {index} has an invalid run_id")
        if not isinstance(tool, str) or not tool.strip():
            raise ValueError(f"Event {index} has an invalid tool name")
        if type(attempt) is not int or attempt < 1:
            raise ValueError(f"Event {index}: attempt must be a positive integer")
        if status not in ("success", "failure"):
            raise ValueError(
                f"Event {index}: status must be 'success' or 'failure'"
            )

        message = event.get("message")
        if message is not None and not isinstance(message, str):
            raise ValueError(f"Event {index}: message must be a string")

        duration = event.get("duration_ms")
        if duration is not None:
            try:
                valid_duration = (
                    not isinstance(duration, bool)
                    and isinstance(duration, (int, float))
                    and math.isfinite(duration)
                    and duration >= 0
                )
            except OverflowError:
                valid_duration = False
            if not valid_duration:
                raise ValueError(
                    f"Event {index}: duration_ms must be a finite "
                    "non-negative number"
                )

        if status == "failure":
            _normalize_error_type(event.get("error_type"))
        elif event.get("error_type") not in (None, ""):
            raise ValueError(
                f"Event {index}: successful events cannot have error_type"
            )

        state = run_state.setdefault(
            run_id,
            {"tool": tool, "last_attempt": 0, "completed": False},
        )

        if state["tool"] != tool:
            raise ValueError(
                f"Event {index}: run_id '{run_id}' cannot change tools"
            )
        if state["completed"]:
            raise ValueError(
                f"Event {index}: no events are allowed after a run succeeds"
            )
        expected_attempt = state["last_attempt"] + 1
        if attempt != expected_attempt:
            raise ValueError(
                f"Event {index}: run '{run_id}' expected attempt "
                f"{expected_attempt}, received {attempt}"
            )

        state["last_attempt"] = attempt
        state["completed"] = status == "success"


def analyze_trace(events):
    """Validate and summarize a sequence of structured execution events."""
    validate_trace(events)

    runs = {}
    category_counts = {category: 0 for category in CATEGORY_POLICIES}
    retryable_failure_count = 0
    non_retryable_failure_count = 0

    for event in events:
        run_id = event["run_id"]
        run = runs.setdefault(
            run_id,
            {
                "run_id": run_id,
                "tool": event["tool"],
                "attempts": 0,
                "final_status": None,
                "recovered": False,
                "failures": [],
            },
        )

        run["attempts"] += 1
        run["final_status"] = event["status"]

        if event["status"] == "failure":
            classification = classify_failure(event["error_type"])
            failure = {
                "attempt": event["attempt"],
                **classification,
            }
            run["failures"].append(failure)
            category_counts[classification["category"]] += 1
            if classification["retryable"]:
                retryable_failure_count += 1
            else:
                non_retryable_failure_count += 1

    run_reports = []
    recovered_run_count = 0
    runs_ending_in_failure = 0
    first_attempt_success_count = 0

    for run in runs.values():
        run["recovered"] = (
            bool(run["failures"]) and run["final_status"] == "success"
        )
        if run["recovered"]:
            recovered_run_count += 1
        if run["final_status"] == "failure":
            runs_ending_in_failure += 1
        if run["attempts"] == 1 and run["final_status"] == "success":
            first_attempt_success_count += 1
        run_reports.append(run)

    run_count = len(run_reports)
    average_attempts = (
        sum(run["attempts"] for run in run_reports) / run_count
        if run_count
        else 0.0
    )

    return {
        "run_count": run_count,
        "event_count": len(events),
        "failure_count": sum(category_counts.values()),
        "recovered_run_count": recovered_run_count,
        "runs_ending_in_failure": runs_ending_in_failure,
        "first_attempt_success_count": first_attempt_success_count,
        "average_attempts": average_attempts,
        "retryable_failure_count": retryable_failure_count,
        "non_retryable_failure_count": non_retryable_failure_count,
        "failure_category_counts": category_counts,
        "runs": run_reports,
    }


def main(argv=None):
    """Load a JSON trace file and print a JSON analysis report."""
    parser = argparse.ArgumentParser(
        description="Analyze structured tool-execution failure traces."
    )
    default_trace = Path(__file__).with_name("sample_trace.json")
    parser.add_argument(
        "trace_file",
        nargs="?",
        type=Path,
        default=default_trace,
        help=f"JSON trace file (default: {default_trace.name})",
    )
    args = parser.parse_args(argv)

    try:
        with args.trace_file.open("r", encoding="utf-8") as trace_file:
            events = json.load(trace_file)
        report = analyze_trace(events)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Failure analysis error: {error}", file=sys.stderr)
        return 2

    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
