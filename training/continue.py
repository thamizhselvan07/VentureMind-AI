"""Continue one dataset revision while recovering existing remote runs."""
import json
import math
from pathlib import Path

STATE = Path("training/run_state.json")


def require_preflight(state):
    """Fail closed for paid launches; existing runs can still be monitored.

    Populate preflight only after inspecting the actual export. References are
    repository paths to review records, not substitutes for performing reviews.
    """
    p = state.get("preflight") or {}
    if state.get("dataset_status") not in ("ready", "succeeded"):
        raise ValueError("Dataset is not ready")
    if p.get("dataset_id") != state["dataset_id"]:
        raise ValueError("Preflight does not match dataset")
    digest = p.get("content_sha256", "")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Actual dataset content hash required")
    count = state.get("verified_row_count")
    if type(count) is not int or count <= 0 or p.get("export_row_count") != count:
        raise ValueError("Recount the exported dataset before launch")
    for key in ("row_inspection", "quality_review", "leakage_review",
                "adaptive_data_review", "visualize_review"):
        record = p.get(key) or {}
        if record.get("status") != "passed" or not record.get("report_path"):
            raise ValueError(f"Pending preflight: {key}")
        if not Path(record["report_path"]).is_file():
            raise ValueError(f"Missing review evidence: {key}")
    credits = p.get("credits") or {}
    remaining = credits.get("remaining")
    if (type(remaining) not in (int, float) or not math.isfinite(remaining)
            or remaining < 0 or not credits.get("checked_at")):
        raise ValueError("Verify current remaining credits before launch")
    quote = credits.get("quoted_cost")
    if quote is not None:
        if (type(quote) not in (int, float) or not math.isfinite(quote)
                or quote < 0 or remaining - quote < 125):
            raise ValueError("Quoted run would violate the 125-credit reserve")
    elif not credits.get("quote_unavailable_reason"):
        raise ValueError("Record the quote or why it is unavailable")
    first_id = "b4514dcf-d90e-496b-9703-3b1a5482f631"
    if state["dataset_id"] == first_id:
        if state["idempotency_key"] != "venturemind-b4514dcf-first-lora":
            raise ValueError("Initial dataset requires its stable idempotency key")
    else:
        revision = p.get("revision") or {}
        for key in ("parent_run", "development_errors", "substantive_changes",
                    "sources", "validation", "intended_metric"):
            if not revision.get(key):
                raise ValueError(f"Missing revision evidence: {key}")
    if state.get("candidate_model") != "Qwen/Qwen3.5-4B" or state.get("max_iterations") != 1:
        raise ValueError("Expected authorized Qwen3.5-4B single-iteration run")

def advance(client, state):
    if state["training_run_id"]:
        return client.autoscientist.get(state["training_run_id"])
    existing = next(iter(client.autoscientist.list(dataset_id=state["dataset_id"])), None)
    if existing is not None:
        return existing
    require_preflight(state)
    recommendation = client.autoscientist.recommend_hyperparams(
        dataset_id=state["dataset_id"], model=state["candidate_model"])
    Path("training/recommendation.json").write_text(
        recommendation.model_dump_json(indent=2))
    return client.autoscientist.create(
        dataset_id=state["dataset_id"],
        model=state["candidate_model"],
        max_iterations=1,
        hyperparams={"training_type": "lora"},
        idempotency_key=state["idempotency_key"])

def main():
    from adaption import Adaption
    state = json.loads(STATE.read_text())
    run = advance(Adaption(), state)
    state["training_run_id"] = run.id
    temp = STATE.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2))
    temp.replace(STATE)
    print(run.model_dump_json(indent=2))

if __name__ == "__main__":
    main()

