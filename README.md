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

## Current release status

The repository has 12 local training seeds, 12 development prompts and 200 evaluation prompts across 20 related scenario families. Adaption reports the larger dataset completed with 1,000 rows; independent export recount and pre-training inspection remain pending. Model training, checkpoint export and final evaluation are pending. The evaluation collection requires independent source-packet expansion and human Tamil review before strong generalization claims.

Validate data and scoring with `python scripts/validate.py`. Start the report interface with `streamlit run app.py` after installing requirements and serving a model. MODEL_ENDPOINT and MODEL_NAME select the server and its model name.

## Automation

The connected project continuation checks the existing Adaption dataset every two hours through December 16. The first proposed run uses Qwen3.5-4B LoRA with one iteration. Ready data, actual row inspection, quality and leakage review, and credit verification remain prerequisites. The SDK continuation can also be run with `python training/continue.py` when ADAPTION_API_KEY is present in the environment. It blocks new launches without recorded preflight evidence; an approved launch spends training credits and records the returned run ID. Repeated invocation reuses the recorded run or idempotency key.

Download a successful checkpoint using `python training/download.py RUN_ID`. Final release requires inspecting the exact base revision and license, loading the exported checkpoint and comparing all three systems with matching settings. Account access for Hugging Face and Kaggle publication is still required.

## First measured development result

The Q4_K_M CPU base checkpoint passed 4/12 strict-format development checks, with English 1/6 and Tamil 3/6. Raw answers, runtime settings and a breakdown of schema and arithmetic problems are in evaluation/results. These are six bilingual case pairs. A correct value can coexist with a flawed explanation. This preliminary result provides no fine-tuning improvement claim.
