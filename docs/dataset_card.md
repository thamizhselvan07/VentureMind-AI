# Dataset card

The local training pilot contains 12 original AI-authored instructions in English, Tamil and mixed English–Tamil. Hypothetical business records are labelled. Two rows use an attributed World Bank definition. The source definition is under CC BY 4.0, and its original paraphrases identify the publisher and indicator. Human Tamil review remains pending.

The 200 benchmark prompts contain 20 template families with ten controlled variants per family. They are a development-stage evaluation collection. Family membership is recorded. Changes in names and numbers create correlated observations. Report family-level uncertainty. The benchmark has synthetic evidence packets and does not yet measure retrieval over live documents or broad independent market-research generalization.

The 12 earlier development prompts are separate. All splits and source IDs must be checked against exported Adaption data before a final evaluation. The Adaption-generated dataset `b4514dcf-d90e-496b-9703-3b1a5482f631` (VentureMind Business Research TA v1) reports succeeded, with 1,000 rows and 1,000 processed in the fresh 2026-12-04 check. A recovered historical two-column export independently contains 1,000 nonempty prompt/completion pairs and zero canonical duplicate rows. This is not a fresh service export; equivalence to the exact training-column transformation remains unverified.

Raw export SHA256: `e5431734f1e46068a109a7c22a1b6113d8a7c237b2142b1bae421093f1958a61`.
Canonical content SHA256: `a42e4cf128d0178bb9aff7e837702c4dcf0a6c918759fa658e40998f0acec707`.
Canonicalization and row-level findings are in `training/adaption_export_audit_2026-12-04.json` and `training/adaption_export_review_2026-12-04_1810.json`.

The export has no external HTTP source URLs or structured source provenance. Supplied hypothetical source IDs are not evidence of external verification or redistribution permission. Exact/contained prompt checks and 30 final-candidate lexical probes found no matches; these do not clear semantic, source-family, translation or paraphrase leakage.

Script presence counts are 966 completions with Tamil and Latin and 34 with Latin without Tamil. These are not language labels or fluency measurements. Human/native Tamil review is 0/1,000. Targeted assistant review has found arithmetic/explanation disagreements, unsupported claims, and Tamil terminology/script defects. It is nonrandom and cannot estimate a dataset-wide error rate.

Adaptive Data's 2026-12-03 diagnostic sample covers 100 rows, grade A, score 9, mean completion quality 9.36 and minimum 2. These are automated dataset diagnostics, not model accuracy. Visualize row-level findings remain unavailable. No successor training dataset is approved; review-only correction candidates must pass source, leakage, development-error and spend gates before use. Final packets and paraphrases are prohibited from training. Release quality and dataset redistribution permission remain pending.
