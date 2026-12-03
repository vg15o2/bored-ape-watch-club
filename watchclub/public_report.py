"""Closed version-1 schema for reports sent to public transports."""

from datetime import date, datetime
import re

from .analyst import INSPECTION_REASONS, MAX_INSPECTIONS
from .collectors import (
    CATEGORY_SOURCES, ENDPOINTS, HEADINGS_PER_NOTE, NOTES, PROGRESS_STATUSES,
    PROGRESS_WORKSTREAM_LIMIT, PUBLIC_BRANCHES, PUBLIC_ORIGIN, REPOSITORIES,
    STAGING_ID, WORKSTREAMS,
)
from .memory import REPORT_HISTORY


UTC_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|\+00:00)")
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
CONTROL = re.compile(r"[\x00-\x1f\x7f\ud800-\udfff]")
SOURCES = {
    **{key: (label, "notes") for key, (label, _, _) in NOTES.items()},
    **{key: (label, "staging" if key == STAGING_ID else "git") for key, label in REPOSITORIES.items()},
    **{key: (label, "http") for key, (label, _) in ENDPOINTS.items()},
}


def utc_time(value):
    if not isinstance(value, str) or not UTC_TIME.fullmatch(value):
        raise ValueError("Invalid UTC observation time")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def valid_time(value):
    try:
        utc_time(value)
    except ValueError:
        return False
    return True


def valid_date(value):
    if not isinstance(value, str) or not ISO_DATE.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def record(required, optional=None):
    fields = {**required, **(optional or {})}
    return lambda value: (
        isinstance(value, dict) and required.keys() <= value.keys() <= fields.keys()
        and all(fields[key](item) for key, item in value.items())
    )


def array(check, limit):
    return lambda value: isinstance(value, list) and len(value) <= limit and all(map(check, value))


def one_of(*choices):
    return lambda value: isinstance(value, str) and value in choices


def pattern(expression):
    return lambda value: isinstance(value, str) and re.fullmatch(expression, value) is not None


def text(value):
    return isinstance(value, str) and CONTROL.search(value) is None


def count(value):
    return type(value) is int and value >= 0


def optional_time(value):
    return value is None or valid_time(value)


source_id = one_of(*SOURCES)
identifier = pattern(r"[a-z0-9][a-z0-9-]*")
watch_states = one_of("watching", "attention", "unavailable", "setup")
collection_error = {"collection_error": one_of("missing", "timeout", "collection-failed")}
progress_entry = record({
    "workstream": one_of(*WORKSTREAMS.values()), "status": one_of(*PROGRESS_STATUSES), "event_date": valid_date,
})
fact_fields = {
    "http": {"status_code": lambda value: type(value) is int and 100 <= value <= 599, "latency_ms": count},
    "git": {
        "branch": lambda value: value is None or one_of(*PUBLIC_BRANCHES, "withheld")(value),
        "head": pattern(r"[0-9a-f]{40}|[0-9a-f]{64}"), "status_count": count, "committed_at": valid_time,
    },
    "staging": {"file_count": count, "directory_count": count},
}
source_record = record({
    "id": source_id, "label": text, "kind": one_of("notes", "git", "staging", "http"),
    "scope": one_of("local", "cloud"), "observed_at": valid_time, "state": text,
    "facts": lambda value: isinstance(value, dict),
}, {"url": text})


def source(value):
    if not source_record(value):
        return False
    key, kind, state = value["id"], value["kind"], value["state"]
    if (value["label"], kind) != SOURCES[key] or (value["scope"] == "cloud" and kind != "http"):
        return False
    if "url" in value and (kind != "http" or value["url"] != PUBLIC_ORIGIN + ENDPOINTS[key][1]):
        return False
    facts = value["facts"]
    if state == "unavailable":
        return record(collection_error)(facts)
    states = ("healthy", "auth-required", "attention") if kind == "http" else ("watching",)
    if state != "stale" and state not in states:
        return False

    required = fact_fields.get(kind, {})
    optional = {}
    if kind == "notes":
        heading = one_of(*NOTES[key][2])
        required = {
            "headings": array(heading, HEADINGS_PER_NOTE), "sha256": pattern(r"[0-9a-f]{64}"),
            "modified_at": valid_time,
        }
        historical = record({"heading": heading, "date": valid_date})
        optional["historical_headings"] = array(historical, HEADINGS_PER_NOTE)
        if key == "themis-notes-state":
            optional["progress_entries"] = array(progress_entry, PROGRESS_WORKSTREAM_LIMIT)
    return record({**required, **collection_error} if state == "stale" else required, optional)(facts)


watches = {
    category: record({
        "state": watch_states, "observed_at": valid_time, "summary": text,
        "source_ids": array(one_of(*ids), len(ids)),
    })
    for category, ids in CATEGORY_SOURCES.items()
}
finding = record({
    "id": identifier, "category": one_of(*CATEGORY_SOURCES), "severity": one_of("info", "attention", "critical"),
    "title": text, "detail": text, "evidence": array(source_id, len(SOURCES)), "next_action": text,
    "first_seen_at": valid_time, "last_seen_at": valid_time, "status": one_of("open", "resolved"),
    "origin": one_of("rule", "codex"),
}, {"evidence_state": one_of("current", "historical")})
activity = record({
    "id": identifier, "at": valid_time, "kind": one_of("finding-opened", "finding-updated", "finding-resolved"),
    "message": text,
})
inspection = record({
    "tool": one_of("inspect"), "source_id": source_id, "reason": one_of(*INSPECTION_REASONS.values()),
})
valid_report = record({
    "schema_version": lambda value: type(value) is int and value == 1,
    "project": record({"id": one_of("themis"), "name": one_of("Themis")}),
    "generated_at": valid_time,
    "agent": record({
        "state": watch_states, "mode": one_of("observation-only", "observation-and-analysis"),
        "summary": text, "last_reasoned_at": optional_time,
        "next_check_minutes": lambda value: count(value) and value > 0,
    }),
    "watches": record({"health": watches["health"]}, {"progress": watches["progress"], "engineering": watches["engineering"]}),
    "sources": array(source, len(SOURCES)),
    "findings": array(finding, REPORT_HISTORY),
    "activity": array(activity, REPORT_HISTORY),
    "reasoning": record({
        "state": one_of("idle", "ready", "unavailable", "limited"), "provider": one_of("codex-chatgpt"),
        "last_run_at": optional_time, "summary": text, "steps": array(inspection, MAX_INSPECTIONS),
    }),
    "availability": record({
        "local_observed_at": optional_time, "cloud_observed_at": optional_time,
        "local_requires_laptop": lambda value: value is True,
    }),
})
