"""Recalculate published LAB06 evidence offline. No runtime, tag checkout or API keys needed."""

from collections import Counter
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator


def project_root():
    for parent in Path(__file__).resolve().parents:
        for candidate in [parent, parent / "project"]:
            if (candidate / "ml/experiments/lab6/artifacts.json").is_file():
                return candidate
    raise RuntimeError("LAB06 artifact manifest missing")


ROOT = project_root()


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def verify():
    manifest = read("ml/experiments/lab6/artifacts.json")
    for name, expected in manifest["normalized_text_sha256"].items():
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT.resolve()), name
        digest = hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest()
        assert digest == expected, "Artifact changed: " + name
    schema = Draft202012Validator(read("ml/experiments/lab6/contract.schema.json"))
    offline_path = "tests/evidence/lab6-ai-20261203/"
    replay = read(offline_path + "cards.json")
    expectations = {
        r["id"]: r for r in read(offline_path + "input-manifest.json")["cases"]
    }
    offline_modes = offline_categories = 0
    for row in replay:
        schema.validate(row["card"])
        offline_modes += (
            row["card"]["mode"] == expectations[row["case"]]["expected_mode"]
        )
        offline_categories += (
            row["card"]["category"] == expectations[row["case"]]["expected_category"]
        )
    packet = read(offline_path + "outage-packet.json")["proposal"]
    assert packet["input"]["history"] and packet["handoff"]["source_candidates"]
    assert (
        len(packet["handoff"]["attempts"]) == 2
        and packet["card"]["draft_reply"] is None
    )
    fresh_path = "ml/experiments/lab6-live-20261207/"
    rows = [
        json.loads(s)
        for s in (ROOT / fresh_path / "results.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if s
    ]
    planned = {r["case_id"]: r for r in read(fresh_path + "plan.json")}
    recorded = read(fresh_path + "summary.json")
    assert len(rows) == len({r["case_id"] for r in rows}) == len(planned)
    modes = categories = 0
    per_case = {}
    for row in rows:
        gold = planned[row["case_id"]]
        assert {
            k: row["input"][k] for k in ["ticket_text", "history", "kb_version"]
        } == gold["request"]
        schema.validate(row["final_card"])
        mode = row["final_card"]["mode"] == gold["expected_mode"]
        category = row["final_card"]["category"] == gold["expected_category"]
        modes += mode
        categories += category
        stat = per_case.setdefault(
            gold["demo_id"], {"observed": 0, "mode_matches": 0, "category_matches": 0}
        )
        stat["observed"] += 1
        stat["mode_matches"] += mode
        stat["category_matches"] += category
        if row["final_card"]["mode"] == "escalate":
            assert row["handoff"] and row["final_card"]["draft_reply"] is None
    assert (
        modes == recorded["checks"]["expected_mode"]
        and categories == recorded["checks"]["expected_category"]
    )
    sent = [s for row in rows for s in row["stages"] if not s.get("not_sent", False)]
    providers = dict(Counter(s["provider"] for s in sent))
    assert providers == recorded["provider_calls"] and all(
        s["http_status"] == 200 for s in sent
    )
    usage = {
        key: sum(s["usage"][key] for s in sent)
        for key in ["prompt_tokens", "completion_tokens"]
    }
    ledger = read(fresh_path + "ledger.json")
    paid = sum(r["billed_micro_usd"] or 0 for r in ledger)
    unknown = sum(
        r["reserved_micro_usd"] for r in ledger if r["billed_micro_usd"] is None
    )
    budget = read(fresh_path + "budget.json")
    assert Decimal(paid) * 89 / 1000000 == Decimal(budget["new_confirmed_rub"])
    assert Decimal(unknown) * 89 / 1000000 == Decimal(budget["new_unknown_reserve_rub"])
    assert Decimal(budget["new_accounted_rub"]) <= Decimal(budget["new_allowance_rub"])
    traces = read(fresh_path + "langfuse-readback.json")
    assert (
        sum(r["expected"] for r in traces)
        == sum(r["observed"] for r in traces)
        == len(sent)
    )
    recorded_traces = read(fresh_path + "verification.json")
    assert not recorded_traces["missing"]
    ablation = read("ml/experiments/lab6/ablation.json")["sol"]
    return {
        "scope": "offline recomputation of saved experiments; no new API calls or queue replay",
        "artifact_hashes_verified": len(manifest["normalized_text_sha256"]),
        "offline": {
            "observed": len(replay),
            "mode_matches": offline_modes,
            "category_matches": offline_categories,
            "input_controls": len(read(offline_path + "redteam.json")),
            "controlled_outages": len(read(offline_path + "degradation.json")),
            "rich_outage_packet": True,
        },
        "live": {
            "observed": len(rows),
            "mode_matches": modes,
            "category_matches": categories,
            "schema_valid": len(rows),
            "provider_calls": providers,
            "per_case": per_case,
            "usage": usage,
            "trace_observations_verified": len(sent),
            "confirmed_rub": budget["new_confirmed_rub"],
            "unknown_reserve_rub": budget["new_unknown_reserve_rub"],
        },
        "ablation": {
            "n": len(ablation["details"]),
            "automatic_without_sol": ablation["automatic_without_sol"],
            "automatic_with_sol": ablation["automatic_with_sol"],
        },
        "new_model_calls": 0,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=True, indent=2))
