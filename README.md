# VentureMind AI

Evidence-grounded business planning for English- and Tamil-speaking entrepreneurs. VentureMind distinguishes observed evidence, scenario assumptions and estimates. The pilot development set includes cash runway, break-even, conversion, retained deposits and underdetermined market claims.

## Reproduce the development baseline

Serve the exact training parent on a compatible OpenAI-style inference endpoint. From the repository root, run:

```sh
python evaluation/pilot.py run outputs-base.jsonl --model Qwen/Qwen3.5-4B
python evaluation/pilot.py score outputs-base.jsonl
```

The client defaults to localhost:8000 and accepts --endpoint. Use a new output path for each run. The scorer checks structured numerical answers. Human review covers grounding, financial reasoning, natural Tamil and feasibility. Raw outputs and configuration are necessary to substantiate model comparisons.

## Data boundaries

Training and development are separate. The research catalog documents geographic scope, reuse decisions and limitations. All pilot transaction data are fictional. No measured benchmark improvement is claimed.
