"""LAB05 Delivery: real local HTTP load/failures, read-only public observations."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time
from urllib.parse import urlsplit
from uuid import uuid4

import httpx

PROJECT = Path(__file__).resolve().parents[2]
PUBLIC_HEALTH = "https://siiski-volchkova-shared-repository-ic7x.onrender.com/health"
CASES = ("uc01", "uc02", "sol", "uc03", "uc04")


def stamp():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def fresh(path):
    if Path(path).exists():
        raise ValueError("Use a new evidence file; existing observations are immutable")


def percentile(values, fraction):
    values = sorted(values)
    return values[max(0, math.ceil(len(values) * fraction) - 1)] if values else None


def sources():
    files = {}
    for folder in ("backend", "ml", "migrations", "frontend"):
        for path in sorted((PROJECT / folder).rglob("*")):
            if (
                path.is_file()
                and "__pycache__" not in path.parts
                and path.suffix in (".py", ".sql", ".txt", ".json", ".jsonl", ".html")
            ):
                files[path.relative_to(PROJECT).as_posix()] = hashlib.sha256(
                    path.read_text(encoding="utf-8-sig").encode()
                ).hexdigest()
    return files


def report_scope():
    return {
        "utc": stamp(),
        "scope": "isolated real HTTP/PostgreSQL/cascade with controlled providers",
        "runtime_sha256": sources(),
        "provider_delay_ms": 40,
        "external_model_calls": 0,
        "not_measured": [
            "real provider throughput/latency",
            "semantic model quality",
            "production load capacity",
        ],
    }


class Audit:
    def __init__(self, base, token, project):
        parsed = urlsplit(base)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in ("127.0.0.1", "localhost", "::1")
            or parsed.username
            or parsed.query
        ):
            raise ValueError("Mutating audit accepts localhost HTTP only")
        import re

        if not re.fullmatch(r"lab5-d(?:019|023)[a-z0-9_-]*", project):
            raise ValueError("Use a dedicated Delivery audit compose project")
        if not token:
            raise ValueError("Synthetic audit token required")
        self.base, self.project = base.rstrip("/"), project
        self.http = httpx.Client(
            base_url=self.base,
            headers={"Authorization": "Bearer " + token},
            timeout=15,
            trust_env=False,
            limits=httpx.Limits(max_connections=160, max_keepalive_connections=32),
        )
        health = self.http.get("/health")
        health.raise_for_status()
        revision = str(health.json().get("revision", ""))
        expected = os.environ.get("AUDIT_EXPECTED_REVISION")
        if health.json().get("baseline_mode") != "cascade" or not (
            revision == expected if expected else revision.startswith("d019-")
        ):
            raise ValueError("Target must match the isolated audit image revision")
        self.health = health.json()

    def docker(self, action, service):
        if action not in (
            "stop",
            "start",
            "pause",
            "unpause",
            "restart",
        ) or service not in ("db", "ai", "worker", "app"):
            raise ValueError("Unsupported audit operation")
        subprocess.run(
            ["docker", action, self.project + "-" + service + "-1"],
            check=True,
            capture_output=True,
            timeout=40,
        )

    def body(self, case, ticket=None):
        return {
            "request_id": str(uuid4()),
            "ticket_ref": ticket or "delivery-d019:" + case + ":" + str(uuid4()),
            "ticket_text": "Где скачать счёт?",
            "history": [],
            "kb_version": "v1",
        }

    def service_ready(self, service):
        if service not in ("db", "ai", "worker", "app"):
            raise ValueError("Unknown audit service")
        for _ in range(100):
            state = subprocess.check_output(
                [
                    "docker",
                    "inspect",
                    "--format",
                    "{{.State.Health.Status}}",
                    self.project + "-" + service + "-1",
                ],
                text=True,
            ).strip()
            if state == "healthy":
                return
            time.sleep(0.3)
        raise RuntimeError("Audit dependency did not become healthy")

    def wait(self, job, timeout=65):
        until = time.monotonic() + timeout
        while time.monotonic() < until:
            response = self.http.get("/api/jobs/" + job)
            if response.status_code == 503:
                time.sleep(0.1)
                continue
            response.raise_for_status()
            value = response.json()
            if value["state"] in ("ready", "manual_review", "superseded"):
                return value
            time.sleep(0.05)
        raise TimeoutError("Local audit wait exceeded")

    def ready(self, service="app"):
        for _ in range(50):
            try:
                if self.http.get("/health").status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.2)
        raise RuntimeError("Audit application did not recover")

    def one(self, number, case=None):
        case = case or CASES[number % len(CASES)]
        start = time.perf_counter()
        try:
            response = self.http.post("/api/demo/tickets", json=self.body(case))
            if response.status_code != 202:
                return {
                    "case": case,
                    "ok": False,
                    "http_status": response.status_code,
                    "latency_ms": (time.perf_counter() - start) * 1000,
                }
            job = response.json()["job_id"]
            status = self.wait(job)
            card = self.http.get("/api/proposals/" + status["proposal_id"]).json()
            expected_manual = case in ("uc03", "uc04", "timeout")
            expected_mode = (
                "clarify"
                if case == "uc02"
                else "escalate"
                if expected_manual
                else "answer"
            )
            ok = (
                status["state"] == ("manual_review" if expected_manual else "ready")
                and card["card"]["mode"] == expected_mode
            )
            if case == "uc04":
                review = self.http.post(
                    "/api/proposals/" + status["proposal_id"] + "/reviews",
                    json={"decision": "rejected", "reason": "Synthetic load review"},
                )
                ok = (
                    ok
                    and review.status_code == 200
                    and review.json()["external_action_performed"] is False
                )
            attempts = self.http.get("/api/jobs/" + job + "/attempts").json()
            return {
                "case": case,
                "ok": ok,
                "http_status": 202,
                "state": status["state"],
                "attempts": len(attempts),
                "providers": [r["provider"] for r in attempts],
                "latency_ms": (time.perf_counter() - start) * 1000,
            }
        except Exception as error:
            return {
                "case": case,
                "ok": False,
                "error": type(error).__name__,
                "latency_ms": (time.perf_counter() - start) * 1000,
            }


def load(audit, output, clients, requests):
    fresh(output)
    result = report_scope()
    result.update(
        health=audit.health,
        requests_per_profile=requests,
        warmup_per_profile=5,
        profiles=[],
    )
    for concurrency in clients:
        warm = [audit.one(n) for n in range(5)]
        if not all(r["ok"] for r in warm):
            result["warmup_failure"] = warm
            save(output, result)
            raise RuntimeError("UC warmup failed; do not measure a broken path")
        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            rows = list(pool.map(audit.one, range(requests)))
        elapsed = time.perf_counter() - started
        good = [row["latency_ms"] for row in rows if row["ok"]]
        profile = {
            "clients": concurrency,
            "requests": requests,
            "successes": len(good),
            "errors": len(rows) - len(good),
            "http_statuses": dict(
                Counter(str(r.get("http_status", "transport")) for r in rows)
            ),
            "elapsed_seconds": elapsed,
            "completed_per_second": len(good) / elapsed,
            "p50_ms": percentile(good, 0.5),
            "p95_ms": percentile(good, 0.95),
            "max_ms": max(good) if good else None,
            "cases": {
                case: {
                    "count": sum(r["case"] == case for r in rows),
                    "successes": sum(r["case"] == case and r["ok"] for r in rows),
                }
                for case in CASES
            },
            "observations": rows,
        }
        result["profiles"].append(profile)
        save(output, result)
        print(
            json.dumps(
                {k: profile[k] for k in ("clients", "successes", "errors", "p95_ms")}
            ),
            flush=True,
        )
    result["max_tested_clients_without_error"] = max(
        (p["clients"] for p in result["profiles"] if not p["errors"]), default=0
    )
    result["absolute_hardware_limit_proven"] = False
    save(output, result)
    return result


def failures(audit, output):
    fresh(output)
    result = report_scope()
    rows = []
    result["checks"] = rows

    def record(name, passed, **fields):
        rows.append({"check": name, "passed": bool(passed), **fields})
        save(output, result)
        if not passed:
            raise AssertionError("Failure scenario did not meet contract: " + name)
        print(name + " PASS", flush=True)

    for case in ("mistral429", "timeout"):
        outcome = audit.one(0, case)
        record(
            case, outcome["ok"] and outcome.get("attempts") == 2, observation=outcome
        )
    original = audit.body("uc01")
    first = audit.http.post("/api/demo/tickets", json=original).json()["job_id"]
    audit.wait(first)
    duplicate = audit.http.post("/api/demo/tickets", json=original)
    record(
        "duplicate_event",
        duplicate.status_code == 202
        and duplicate.json()["duplicate"]
        and duplicate.json()["job_id"] == first,
    )
    # Actual dependency stops affect ONLY this isolated Compose project.
    audit.docker("stop", "ai")
    try:
        outcome = audit.one(0, "uc01")
        # This scenario's expected outcome differs from an ordinary UC01 answer.
        record(
            "ai_service_unavailable",
            outcome.get("state") == "manual_review" and outcome.get("attempts") == 2,
            observation=outcome,
        )
    finally:
        audit.docker("start", "ai")
    audit.service_ready("ai")
    record("ai_service_recovered", audit.one(0)["ok"])
    saved = audit.http.get("/api/proposals").json()
    audit.docker("stop", "db")
    try:
        health = audit.http.get("/health")
        tickets = audit.http.get("/api/tickets")
        record(
            "database_unavailable",
            health.status_code == 503
            and tickets.status_code == 503
            and health.headers.get("retry-after") == "5",
            health_status=health.status_code,
            tickets_status=tickets.status_code,
        )
    finally:
        audit.docker("start", "db")
    audit.ready()
    restored = audit.http.get("/api/proposals").json()
    record("database_recovered_without_api_restart", restored == saved)
    record("post_recovery_request", audit.one(0)["ok"])
    audit.docker("pause", "worker")
    try:
        queued = []
        for _ in range(100):
            response = audit.http.post("/api/demo/tickets", json=audit.body("uc01"))
            if response.status_code != 202:
                record(
                    "queue_admission_boundary",
                    False,
                    accepted=len(queued),
                    status=response.status_code,
                )
            queued.append(response.json()["job_id"])
        overflow = audit.http.post("/api/demo/tickets", json=audit.body("uc01"))
        record(
            "queue_admission_boundary",
            overflow.status_code == 503,
            accepted=len(queued),
            overflow_status=overflow.status_code,
        )
    finally:
        audit.docker("unpause", "worker")
    audit.wait(queued[-1])
    states = [audit.http.get("/api/jobs/" + job).json()["state"] for job in queued]
    record(
        "queue_drains_after_worker_resume",
        all(s == "ready" for s in states),
        completed=len(states),
    )
    audit.docker("restart", "worker")
    audit.docker("restart", "app")
    audit.ready()
    record(
        "restart_preserves_access_and_saved_card",
        audit.http.get("/api/jobs/" + first).json()["proposal_id"] is not None,
    )
    result["all_passed"] = all(row["passed"] for row in rows)
    save(output, result)
    return result


def probe(output, samples, interval):
    fresh(output)
    rows = []
    result = {
        "scope": "read-only public health samples, not continuous uptime",
        "url": PUBLIC_HEALTH,
        "start_utc": stamp(),
        "samples": rows,
        "authenticated_writes": False,
        "new_deploy": False,
    }
    with httpx.Client(timeout=20, trust_env=False, follow_redirects=False) as client:
        for n in range(samples):
            started = time.perf_counter()
            row = {"utc": stamp()}
            try:
                response = client.get(PUBLIC_HEALTH)
                body = response.json() if response.status_code == 200 else {}
                row.update(
                    http_status=response.status_code,
                    ok=response.status_code == 200 and body.get("status") == "ok",
                    revision=body.get("revision"),
                    baseline_mode=body.get("baseline_mode"),
                )
            except Exception as error:
                row.update(ok=False, error=type(error).__name__)
            row["latency_ms"] = (time.perf_counter() - started) * 1000
            rows.append(row)
            result.update(
                end_utc=stamp(), successful=sum(r["ok"] for r in rows), total=len(rows)
            )
            good = [r["latency_ms"] for r in rows if r["ok"]]
            result.update(
                sample_availability=result["successful"] / len(rows),
                p50_ms=percentile(good, 0.5),
                p95_ms=percentile(good, 0.95),
            )
            save(output, result)
            print(
                "public health sample "
                + str(n + 1)
                + "/"
                + str(samples)
                + " ok="
                + str(row["ok"]),
                flush=True,
            )
            if n + 1 < samples:
                time.sleep(interval)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("load", "failures", "probe"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:18670")
    parser.add_argument("--project", default="lab5-d019-audit")
    parser.add_argument("--clients", default="1,2,4,8,16")
    parser.add_argument("--requests", type=int, default=40)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--interval", type=float, default=30)
    args = parser.parse_args()
    if args.mode == "probe":
        if not 1 <= args.samples <= 1000 or args.interval < 0:
            raise ValueError("Invalid observation bounds")
        probe(args.output, args.samples, args.interval)
    else:
        audit = Audit(
            args.base_url, os.environ.get("DEMO_OPERATOR_TOKEN"), args.project
        )
        try:
            if args.mode == "load":
                clients = [int(v) for v in args.clients.split(",")]
                if (
                    not clients
                    or any(not 1 <= c <= 128 for c in clients)
                    or not 1 <= args.requests <= 200
                ):
                    raise ValueError("Invalid isolated load bounds")
                load(audit, args.output, clients, args.requests)
            else:
                failures(audit, args.output)
        finally:
            audit.http.close()


if __name__ == "__main__":
    main()
