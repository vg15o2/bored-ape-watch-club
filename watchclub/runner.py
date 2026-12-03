"""Collect a public report and persist watcher state for its scope."""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import tempfile
import time

from .analyst import Codex, investigate, supports_finding
from .collectors import CATEGORY_SOURCES, ENDPOINTS, NOTICE_STATES, Collector, timestamp
from .memory import RuntimeLog, fingerprint, open_memory, run_lock


DEFAULT_RUNTIME = Path(".runtime/watchclub")
CHECK_MINUTES = 15
FAILED_RETRY_DELAY = timedelta(minutes=30)


def elapsed_ms(start):
    return round((time.monotonic() - start) * 1000)


def health_findings(memory, sources, at):
    with memory.db:
        for source_id in ENDPOINTS:
            source = sources[source_id]
            finding_id = f"rule-{source_id}-availability"
            if source["state"] in {"healthy", "auth-required"}:
                memory.resolve_finding(finding_id, at)
                continue
            label = source["label"]
            if source["state"] in NOTICE_STATES:
                detail = "The latest public probe could not establish an HTTP response."
            else:
                detail = f"The public endpoint returned HTTP {source['facts']['status_code']}."
            memory.upsert_finding({
                "id": finding_id, "category": "health", "severity": "attention",
                "title": f"{label} needs attention", "detail": detail,
                "evidence": [source_id], "next_action": "Review the next public availability check.",
                "origin": "rule",
            }, at)


def watch_summary(category, items):
    current = [item for item in items if item["state"] not in NOTICE_STATES]
    if not current:
        state = "unavailable"
    elif len(current) != len(items) or any(item["state"] == "attention" for item in current):
        state = "attention"
    else:
        state = "watching"
    if category == "health":
        healthy = sum(item["state"] == "healthy" for item in current)
        auth = sum(item["state"] == "auth-required" for item in current)
        failed = len(current) - healthy - auth
        no_response = len(items) - len(current)
        summary = f"{healthy} responding, {auth} requiring authentication, {failed} returning errors, {no_response} unavailable."
    else:
        label = "project notes" if category == "progress" else "registered engineering sources"
        summary = f"Observed {len(current)} of {len(items)} {label}."
    if any(item["state"] == "stale" for item in items):
        summary += " Earlier observations were retained."
    dated = current or [item for item in items if item["state"] == "stale"] or items
    return {
        "state": state, "observed_at": max(item["observed_at"] for item in dated),
        "summary": summary, "source_ids": [item["id"] for item in items],
    }


def collect_report(
    scope, root, runtime, *, analyze=False, force_analysis=False, output=None,
    now=None, clock=None, collector=None, model=None,
):
    if scope not in {"local", "cloud"}:
        raise ValueError("unknown scope")
    runtime = Path(runtime)
    collector = Collector(root) if collector is None else collector
    if clock is None:
        def clock():
            return now or datetime.now(timezone.utc)

    with run_lock(runtime, scope), open_memory(runtime / f"{scope}.sqlite3") as memory:
        log = RuntimeLog(runtime, scope)
        try:
            report = _collect(scope, runtime, analyze, force_analysis, clock, collector, model, memory, log)
            if output is not None:
                write_report(output, report)
            return report
        finally:
            log.close()


def _reason(runtime, analyze, force_analysis, clock, model, observe, sources, memory, log):
    semantic = fingerprint(sources.values())
    latest = memory.latest_investigation()
    matching = memory.latest_investigation(semantic)
    success = memory.latest_investigation(successful=True)
    reasoning = {
        "state": "idle", "provider": "codex-chatgpt", "last_run_at": latest["at"] if latest else None,
        "summary": "Observations changed since the last investigation." if latest else "", "steps": [],
    }
    current_findings = []
    failed = matching is not None and matching["state"] == "unavailable"
    investigated = success is not None and success["fingerprint"] == semantic and not failed
    if investigated or failed:
        current = success if investigated else matching
        reasoning.update(
            state=current["state"], summary=current["summary"], steps=current["steps"], last_run_at=current["at"],
        )
        current_findings = current.get("finding_ids", [])

    reason_time = clock()
    cooldown = failed and reason_time < datetime.fromisoformat(matching["at"].replace("Z", "+00:00")) + FAILED_RETRY_DELAY
    if not (force_analysis or (analyze and not investigated and not cooldown)):
        return reasoning, current_findings

    reasoned_at = timestamp(reason_time)
    receipt = memory.reserve_investigation(reasoned_at, semantic)
    if receipt is None:
        reasoning.update(state="limited", summary="The UTC daily investigation limit was reached.", steps=[])
        return reasoning, []

    started = time.monotonic()
    inspected = []

    def inspect_source(source_id):
        item = memory.retain_sources([observe(source_id)])[0]
        sources[source_id] = item
        inspected.append(source_id)
        return item

    active_model = Codex(runtime / "receipts") if model is None else model
    result, findings, reviewed = investigate(active_model, list(sources.values()), inspect_source)
    resolved = []
    if result["state"] == "ready":
        for earlier in memory.open_codex_findings():
            source = sources[earlier["evidence"][0]]
            if (
                source["id"] in reviewed and source["state"] not in NOTICE_STATES
                and not supports_finding(earlier["classification"], source)
            ):
                resolved.append(earlier["id"])
    current_findings = [finding["id"] for finding in findings]
    completed_at = timestamp(clock())
    memory.finish_investigation(
        receipt, fingerprint(sources.values()), {**result, "finding_ids": current_findings},
        findings, resolved, completed_at,
    )
    log.event(completed_at, "investigation", result["state"], elapsed_ms(started), inspected)
    reasoning.update(last_run_at=reasoned_at, **result)
    return reasoning, current_findings


def _collect(scope, runtime, analyze, force_analysis, clock, collector, model, memory, log):
    def observe(source_id):
        item = collector.observe(source_id, scope)
        item["observed_at"] = timestamp(clock())
        return item

    started = time.monotonic()
    sources = {
        item["id"]: item
        for item in memory.retain_sources([observe(source_id) for source_id in collector.ids(scope)])
    }
    log.event(timestamp(clock()), "collection", "attention" if any(
        source["state"] in NOTICE_STATES | {"attention"} for source in sources.values()
    ) else "complete", elapsed_ms(started), sources)
    reasoning, current_findings = _reason(
        runtime, analyze and scope == "local", force_analysis and scope == "local",
        clock, model, observe, sources, memory, log,
    )
    at = timestamp(clock())
    health_findings(memory, sources, at)
    newest_observation = max(source["observed_at"] for source in sources.values())
    last_successful = memory.latest_investigation(successful=True)
    watches = {
        category: watch_summary(category, [sources[source_id] for source_id in source_ids])
        for category, source_ids in CATEGORY_SOURCES.items()
        if category == "health" or scope == "local"
    }
    analysis_ready = reasoning["state"] == "ready"
    return {
        "schema_version": 1,
        "project": {"id": "themis", "name": "Themis"},
        "generated_at": at,
        "agent": {
            "state": "watching",
            "mode": "observation-and-analysis" if analysis_ready else "observation-only",
            "summary": (
                "Checked local project notes, engineering sources and public endpoints."
                if scope == "local" else "Checked three public endpoints."
            ),
            "last_reasoned_at": last_successful["at"] if last_successful else None,
            "next_check_minutes": CHECK_MINUTES,
        },
        "watches": watches,
        "sources": list(sources.values()),
        "findings": memory.findings(current_findings),
        "activity": memory.activity(scope),
        "reasoning": reasoning,
        "availability": {
            "local_observed_at": newest_observation if scope == "local" else None,
            "cloud_observed_at": newest_observation if scope == "cloud" else None,
            "local_requires_laptop": True,
        },
    }


def write_report(output, report):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", prefix=f".{output.name}.", dir=output.parent, delete=False,
    ) as file:
        pending = Path(file.name)
        try:
            json.dump(report, file, indent=2, ensure_ascii=True, allow_nan=False)
            file.write("\n")
            file.close()
            os.replace(pending, output)
        finally:
            pending.unlink(missing_ok=True)
