# VentureMind V11 data

Each preference row contains a business question, a preferred answer and a rejected alternative. The dashboard accepts free-form briefs. Training and evaluation use separate data formats.

## How the V11 file was assembled

The preparation pass considered two prior exports in order. It kept the V6 version when normalized prompts overlapped. Six fictional scenarios, each written in English and Tamil, added 12 further pairs.

| Source | Rows inspected | Pairs retained |
| --- | ---: | ---: |
| V6 bilingual alignment export | 12,048 | 10,523 |
| V10 quality-optimized export | 12,048 | 2,013 |
| New bilingual cases | 12 | 12 |
| **Total** | **24,108** | **12,548** |

The source CSV uses `prompt`, `chosen` and `rejected`. Adaption mapped the first field to `original_prompt`. The dataset record `07577459-03ab-49be-978b-d460d62502ca` reports **12,548 processed rows**. The [published model card](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf#training-data) reports **12,154 training rows**. The available records do not explain the 394-row difference.

### Example of a training decision

Consider a fictional repair service in Salem with monthly fixed costs of ₹36,000. It charges ₹650 per visit and incurs ₹410 in variable costs.

| Response | Reasoning |
| --- | --- |
| Preferred | Each visit contributes ₹650 − ₹410 = ₹240. The business needs ₹36,000 ÷ ₹240 = **150 visits per month**. |
| Rejected | Dividing fixed costs by the full visit fee gives 56 visits. This leaves out the cost of delivering each visit. |

The corresponding Tamil case asks the same financial question. The pair teaches why a calculation must use the correct quantity, even when an alternative answer looks plausible.

## Checks on the input file

The preparation pass filtered placeholders, very short fields, identical answers, some off-target scripts and exact matches to 23 protected evaluation strings. It normalized prompts with Unicode NFKC, case folding and whitespace collapse before deduplication.

A recount of the input CSV on 14 December 2026 found 12,548 complete triples, 12,548 unique normalized prompts and zero identical normalized answer pairs. Of these, 948 prompts contained Tamil script and 933 rows contained Tamil script in all three fields. Script presence alone cannot establish language quality.

Comparing normalized prompts against the 200 public benchmark questions and 12 validation questions yielded zero exact matches. Translations, paraphrases and related scenarios may still overlap. The inherited answers have not all been reviewed for factual accuracy or preference correctness.

**CSV SHA-256** `7f5178f5fdd3b3cb4704dd179002bffb712c3760b9f726c22dd9a0fcc5d434ec`

The repository includes the original pilot data and evaluation materials. The full V11 preference export remains outside the repository pending review of inherited redistribution rights.

## Public evaluation materials

| File | Coverage | Purpose |
| --- | --- | --- |
| [Training seeds](../data/train.jsonl) | 12 examples | Original pilot covering English, Tamil and mixed-language questions |
| [Validation prompts](../data/validation.jsonl) | 12 prompts in 6 English–Tamil pairs | Development checks |
| [Benchmark](../data/benchmark.jsonl) | 200 prompts in 20 families | Controlled variations on business decisions |
| [Answer keys](../evaluation/benchmark_key.jsonl) | 200 records | Numerical targets where defined and review criteria |
| [Evidence catalog](../research/evidence_catalog.json) | Historical source records | Optional local references with dates, limitations and use terms |

The benchmark contains 85 English and 115 Tamil prompts. Finance accounts for 20 prompts in each language. Thirty additional prompts target Tamil quality. Other tasks cover market research, idea validation, competitor analysis, unsupported claims and execution. Variants within each family are related, so the [paired analysis](../evaluation/paired_report.md) resamples whole families.

The original pilot includes two attributed paraphrases of a World Bank definition under CC BY 4.0. The original source URLs are recorded with the examples. The [V1 audit and provenance record](https://github.com/thamizhselvan07/VentureMind-AI/blob/0fbb228b6a89f7afb50bd899709ff65c76a36182/docs/dataset_card.md) documents that earlier export separately.

[Model card](model_card.md) · [Evaluation rubric](../evaluation/rubric.md) · [Back to the project](../README.md)
