"""Advance one authorized dataset to one LoRA run; persist before waiting."""
import json
from pathlib import Path
from adaption import Adaption

STATE=Path("training/run_state.json")
def main():
    state=json.loads(STATE.read_text())
    client=Adaption()
    if state["training_run_id"]:
        print(client.autoscientist.get(state["training_run_id"]).model_dump_json(indent=2))
        return
    recommendation=client.autoscientist.recommend_hyperparams(
        dataset_id=state["dataset_id"], model=state["candidate_model"])
    Path("training/recommendation.json").write_text(recommendation.model_dump_json(indent=2))
    run=client.autoscientist.create(dataset_id=state["dataset_id"],
        model=state["candidate_model"],max_iterations=1,
        hyperparams={"training_type":"lora"},
        idempotency_key=state["idempotency_key"])
    state["training_run_id"]=run.id
    temp=STATE.with_suffix(".tmp")
    temp.write_text(json.dumps(state,indent=2))
    temp.replace(STATE)
    print(run.model_dump_json(indent=2))
if __name__=="__main__":
    main()
