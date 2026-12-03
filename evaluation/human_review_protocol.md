# Human review protocol (v1)

The automatic finance check measures structure and a numeric answer. It does not validate the explanation, citation support, feasibility or Tamil fluency. Do not describe its score as overall model accuracy.

## Prepare a review

Run evaluation/evaluate.py score with a new --review path. Keep raw predictions, the run configuration and the emitted score report (which hashes prompts, keys and predictions). Preserve the generated review file unchanged; create a separate annotated copy for each reviewer. Keep evaluation packets, prompts, answers and paraphrases out of training.

For each reviewed row, add a reviewer_id and reviewed_at (ISO date or timestamp), and set each assessed dimension to JSON true or false. Leave unassessed dimensions null. Never fill review judgments with an assistant-generated estimate and call them human review.

Use a reviewer identifier appropriate for public release, not personal contact information. Maintain private attribution separately if needed. The reporting script checks presence of attribution; it does not authenticate identities.

## Binary judgments

| Dimension | Pass criterion |
|---|---|
| grounding | Material factual claims and cited source IDs are supported by supplied evidence; assumptions and estimates are identified. Unsupported claims or invented citations fail. |
| reasoning | Calculations, units and explanation agree; missing/contradictory evidence is handled correctly; abstention identifies the actual missing information. A correct JSON value with a wrong explanation fails. |
| language_quality | Meaning is accurate and natural in the requested language. Tamil requires a competent Tamil reviewer, including checks for unnatural terminology and English-to-Tamil meaning drift. |
| actionability | Recommendations fit the stated constraints and provide feasible next steps where the task calls for them; irrelevant or unsupported guarantees fail. For a calculation-only task, a clear usable answer can pass without invented business recommendations. |

Record notes and supporting source IDs in additional fields. Do not alter numeric_pass to repair an automatic scoring failure; fix the scorer separately and produce a versioned rescore. For disagreement between reviewers, retain both original annotations and create a separately attributed adjudication file. Do not combine duplicate row IDs into a single report input.

Review model outputs in a blinded, shuffled presentation where practical; retain a separate mapping to model and original row ID. Keep paired translations and related scenarios in the same split. Report coverage by language and task instead of presenting reviewed subsets as the entire evaluation set.

## Summarize

    python evaluation/review_summary.py outputs/review-annotated.jsonl

The report includes input hash, total rows, fully reviewed coverage, dimension pass/reviewed/pending counts by language and category, and finance value-plus-reasoning counts. A fully reviewed row has all four judgments, regardless of whether they pass. For finance, the joint numerator requires both numeric_pass=true and reasoning=true; the assessed denominator requires both fields to be present. Pending rows are not silently counted as failures or excluded from coverage.

The script can summarize incomplete files but cannot determine whether rows are missing from the intended evaluation set. Reconcile IDs against the generated complete review before reporting study-wide coverage. Report the full evaluation denominator, assessed denominator and pending count together. Empty inputs have no measured accuracy.

## Model selection and final evaluation

Use development results to choose revisions. Before final inference, freeze an independently sourced, source-diverse test packet manifest, document source licenses and provenance, and pre-register promotion criteria and unacceptable regressions. The existing 200 prompts across 20 correlated families do not establish broad generalization. No independent final packet set or human review is claimed by this protocol.

Compare exact base, strongly prompted base and tuned under matched evidence, quantization, runtime and decoding. Retain exact checkpoint identities and prompt configurations. Use family-level uncertainty analysis because related variants and translations are correlated. New source-diverse final packets are required if inspected final-test mistakes influence later training. Check licenses and downloaded checkpoint integrity before publishing weights.
