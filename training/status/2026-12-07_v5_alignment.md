# December 7, 2026 — Adaption V5 alignment reconciliation

Source: live Adaption dataset status/evaluation and AutoScientist run records retrieved December 7. Counts below are platform metadata unless explicitly stated; no new exports or checkpoint bytes were inspected.

| Version | Dataset ID | Reported rows | Run ID | Platform win rate |
|---|---|---:|---|---:|
| V1 | b4514dcf-d90e-496b-9703-3b1a5482f631 | 1000 | d7fb4b0f-95c4-4aba-92d1-f7d10384875b | 11.62% |
| V2 | 8cc14931-a46f-4378-b4ca-a5cb9030c52f | 200 | — | — |
| V3 | f2c21726-ed8a-4fe0-b332-2c57ffcf9b79 | 1200 | 6b98c5bb-34b0-4d58-84a2-2c0a793cd846 | 30.93% |
| V4 | 00665a62-4381-4e5e-b81e-2a2e637e3285 | 300 | 0f2cb09c-2034-4d80-856f-10b96d8a998e | 28.50% |
| V5 | ed238b56-2790-457e-8dbd-7ac4e85c8b1b | 1000 | cc5893ba-1e8d-428b-a515-ad7ce259e30a | 57.71% |

All listed datasets and runs succeeded. V4 augmented dataset 13534817-8e94-4034-b585-b3c255f5400d reports 999 rows. V5 augmented dataset ccf30488-3f21-4e60-958c-9a2b06f9c276 reports 12,048 processed preference rows (152 below requested 12,200; above 12,000 threshold). The run references the original V5 dataset; exact effective training split and augmented dataset linkage require confirmation. No expanded-set quality report is available. Original V5 sampled quality B/8.7, mean chosen completion 8.95, minimum 2, normalized diversity 0.551795 (100 sampled rows). V3 description unexpectedly references Tanzania/Hazina; actual contamination unverified (Adaption report aecfbbf0-3b44-40aa-b837-8be2bff05214).

V5 Qwen/Qwen3.5-4B alignment run completed 2026-12-07T08:59:09.307Z, one iteration, target 0.85, best 0.5771, checkpoint reported downloadable. DPO fraction 1, LoRA rank 16 alpha 32, one epoch, LR 1e-5, beta 0.1, cosine scheduler, warmup 0.1. V5 is the leading reported candidate, not a promoted release. Run comparisons use potentially different dataset-derived evaluations; denominator unavailable. Independent task accuracy, English/Tamil breakdown and matched base/prompted/tuned scores remain unknown. Historical base pilot remains 4/12 strict-format only (EN 1/6, TA 3/6). No new software tests or inference were run for this documentation update.

V3 used two iterations, unlike the local single-iteration policy. Subsequent runs are exploratory and full preflight compliance is unverified. Preserve the existing gates; no automatic duplicate launch. Latest credit balance and actual charges unknown.

## Next steps
1. Download V5 best DPO checkpoint using authenticated dashboard or SDK (https://docs.adaptionlabs.ai/autoscientist/download-the-model/); verify archive and exact base revision/license. Never commit credentials.
2. Export V5 expanded rows; hash and audit chosen/rejected ranking, arithmetic, evidence, Tamil, duplicate families and held-out leakage. Obtain human review and actual credit quote.
3. Run matched development comparisons with exact base, prompted base and V5; preserve raw outputs and report denominators and regressions. Freeze independent source-diverse final test before final verification.
4. V6 only after substantive error-driven revision and preflight. Rank 32 / two epochs are hypotheses, not recommendations or guaranteed gains. No V6 launched. Target independent >=85% and separately platform >=85%; deadline Dec 15, submission Dec 17.
