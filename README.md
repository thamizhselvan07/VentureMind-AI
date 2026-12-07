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

Training and development are separate. The research catalog documents geographic scope, reuse decisions and limitations. All pilot transaction data are fictional. No independently measured benchmark improvement is claimed.

## Current release status

**December 7, 2026:** Adaption reports completed V1, V3, V4 and V5 training runs. V5 DPO alignment is the leading platform-reported candidate (57.71% win rate versus 11.62% V1, 30.93% V3 and 28.50% V4). The expanded V5 preference dataset reports 12,048 rows. These are dataset-derived platform metrics, not independent task accuracy; comparisons are not matched. The 85% target is unmet. See [latest training reconciliation](training/status/2026-12-07_v5_alignment.md) for run IDs, limitations and next steps. No trained weights or final model release have been verified.

The repository has 12 local training seeds, 12 development prompts and 200 evaluation prompts across 20 related scenario families. Adaption reports the larger dataset completed with 1,000 rows, independently recounted from a recovered historical export. Targeted audits found arithmetic, provenance and language defects; no release quality clearance is claimed. The first Qwen3.5-4B LoRA run succeeded on December 4, 2026 (run d7fb4b0f-95c4-4aba-92d1-f7d10384875b). Checkpoint download/loading, matched model evaluation and release remain pending. The evaluation collection requires independent source-packet expansion and human Tamil review before strong generalization claims.

Validate data and scoring with `python scripts/validate.py`. Start the report interface with `streamlit run app.py` after installing requirements and serving a model. MODEL_ENDPOINT and MODEL_NAME select the server and its model name. The app optionally includes user-selected records from the historical local evidence catalog, preserving source IDs, dates, limitations and reuse terms. No sources are selected by default; reference-only entries are discovery leads, not live-verified numerical evidence. Final-evaluation packets are never loaded by the app.

## Automation

The connected project continuation checks the existing run every two hours through the configured December 15, 2026 end. The first run completed one Qwen3.5-4B LoRA iteration; scheduled checks never authorize duplicate or subsequent training. Any later run requires the substantive dataset, measured development-error, source/leakage and credit gates in training/improvement_policy.md. The completion target is December 15, ahead of the user-supplied December 17 submission deadline. The SDK continuation can also be run with `python training/continue.py` when ADAPTION_API_KEY is present in the environment. It blocks new launches without recorded preflight evidence; an approved launch spends training credits and records the returned run ID. Repeated invocation reuses the recorded run or idempotency key.

Download a successful checkpoint using `python training/download.py RUN_ID`. Final release requires inspecting the exact base revision and license, loading the exported checkpoint and comparing all three systems with matching settings. Account access for Hugging Face and Kaggle publication is still required.

## First measured development result

The Q4_K_M CPU base checkpoint passed 4/12 strict-format development checks, with English 1/6 and Tamil 3/6. Raw answers, runtime settings and a breakdown of schema and arithmetic problems are in evaluation/results. These are six bilingual case pairs. A correct value can coexist with a flawed explanation. This preliminary result provides no fine-tuning improvement claim.
