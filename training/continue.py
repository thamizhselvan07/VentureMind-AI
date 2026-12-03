"""Continue one dataset revision while recovering existing remote runs."""
import json
from pathlib import Path

STATE = Path("training/run_state.json")

def advance(client, state):
    if state["training_run_id"]:
        return client.autoscientist.get(state["training_run_id"])
    existing = next(iter(client.autoscientist.list(dataset_id=state["dataset_id"])), None)
    if existing is not None:
        return existing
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
