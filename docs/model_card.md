# VentureMind model status — December 10, 2026

Adaption's live run listing reports seven completed training runs, all with `download_available=true`. Download availability is a service flag: checkpoint bytes, exact parent/tokenizer revisions, model loading and release reproduction have not been verified here. No checkpoint is promoted as release-ready.

| Experiment label | Model | Dataset ID | Run ID | Platform best win rate |
| --- | --- | --- | --- | ---: |
| V1 | Qwen/Qwen3.5-4B | b4514dcf-d90e-496b-9703-3b1a5482f631 | d7fb4b0f-95c4-4aba-92d1-f7d10384875b | 11.62% |
| V3 | Qwen/Qwen3.5-4B | f2c21726-ed8a-4fe0-b332-2c57ffcf9b79 | 6b98c5bb-34b0-4d58-84a2-2c0a793cd846 | 30.93% |
| V4 | Qwen/Qwen3.5-4B | 00665a62-4381-4e5e-b81e-2a2e637e3285 | 0f2cb09c-2034-4d80-856f-10b96d8a998e | 28.50% |
| V5 | Qwen/Qwen3.5-4B | ed238b56-2790-457e-8dbd-7ac4e85c8b1b | cc5893ba-1e8d-428b-a515-ad7ce259e30a | 57.71% |
| V6 | Qwen/Qwen3.5-4B | ccf30488-3f21-4e60-958c-9a2b06f9c276 | 3345d106-914a-4420-8fb9-57031c773c91 | 64.63% |
| V7 | Qwen/Qwen3.5-9B | 346293d2-5c00-402c-a6fd-38d08e35d87f | 3960dfef-a1b8-4eef-970d-27b7b9c84873 | 55.69% |
| V8 | Qwen/Qwen3.5-4B | 62b1f5b1-d867-449f-9236-48549c26e4dc | 9d43e8aa-5377-44fe-89e3-972405eaa910 | 53.48% |

These experiment labels distinguish runs; V6 uses the dataset named V5 bilingual contrastive alignment (augmented). V2 is the targeted repair dataset, not a separately listed trained checkpoint. Dataset identifiers do not prove the exact effective train/evaluation splits or parent-child lineage.

V6 has the highest reported platform score in this listing, 64.63%, which is 20.37 percentage points below the separate 85% platform target. It is a candidate for checkpoint verification, not a verified best model. V7 and V8 report lower scores, but evaluation packets and denominators may differ; these figures cannot establish a regression, improvement over V1 or a matched ranking. The connector does not expose the score's numerator, denominator, English/Tamil breakdown or exact evaluator details. No independently measured 85% task-accuracy result is available, so the independent accuracy gap cannot be quantified.

V6 and V8 are alignment runs on Qwen/Qwen3.5-4B, with one AutoScientist iteration, LoRA rank 32/alpha 64, two epochs, learning rate 1e-5 and DPO beta 0.1. V7 uses Qwen/Qwen3.5-9B, one iteration, rank 16/alpha 32 and one epoch at learning rate 1e-5/beta 0.1. These are recorded run settings, not a recommendation or evidence that more epochs, rank or parameters improve quality. V3 completed two iterations; that differs from the local single-iteration policy, and retrospective preflight compliance is unverified.

Compare the exact training parent, strongly prompted parent and tuned checkpoint with matched evidence, runtime, quantization, decoding and hardware. Independent trained-model accuracy with numerator/denominator, English/Tamil results, human review and paired regressions remain pending. Historical 4-bit base pilot only: 4/12 strict-format passes (English 1/6, Tamil 3/6; six paired families), retaining its original scoring provenance. It is neither tuned-model nor overall accuracy and is not a matched baseline for these later runs.

Release requires checkpoint byte hashes, exact parent/tokenizer revisions, license and identity permission checks, a clean load/reproduction test, actual dataset content/provenance and leakage review, and independent measured evaluation. Final-source candidates remain unfrozen and prohibited from training, including translations and paraphrases. No published model-weight artifact has been verified here. Actual Adaption credits used/remaining and ChatGPT credit balance are unavailable; historical estimates or voucher quotes are not verified charges.

Stop paid optimization by December 14, 2026 at 23:59 Asia/Calcutta. Use December 15 for final reporting and release preparation; the user-supplied final submission deadline is December 17. Further runs require substantive error-driven revisions, actual row and human language review, independent evaluation protection, credit verification and cost quotes under the experiment policy. A scheduled check never justifies duplicate training or bypassing an unmet gate.
