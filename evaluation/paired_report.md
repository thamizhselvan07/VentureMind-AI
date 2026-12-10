# Paired finance-structure report

After obtaining complete, genuinely matched predictions, run:

    python evaluation/paired_report.py --prompts data/benchmark.jsonl --keys evaluation/benchmark_key.jsonl --base outputs/base.jsonl --prompted outputs/prompted.jsonl --tuned outputs/tuned.jsonl

Each prediction file must have its sibling .config.json manifest. The command first checks recorded comparison provenance, the actual prompt-file hash and complete matching IDs in all three prediction files and the answer keys. It then re-scores raw predictions using finance-structure-v4; it does not trust previously annotated pass flags.

The report contains pass numerators and row denominators for each side, rate differences (right minus left), improved and regressed row IDs, family counts, hashes for evidence/keys/predictions/configs, and separate English/Tamil or other language groups. It reports three contrasts: base to prompted, base to tuned, prompted to tuned. The pooled result is limited to finance rows; other tasks and human reasoning judgments are not included.

## Uncertainty method

The script uses 2,000 seeded paired cluster bootstrap replicates. Each replicate samples the observed number of families with replacement. Every sampled family contributes all its rows and both models' outcomes; translations and variants therefore remain together when their family IDs match. The statistic is the row-weighted pass-rate difference, recomputed using the sampled row denominator. Displayed endpoints use the empirical lower/upper 2.5% and 97.5% order statistics.

Correct family assignment is essential. Source-linked or otherwise related cases may need a broader shared family than the existing labels. The tool cannot infer those dependencies.

With fewer than two families the interval is null. Small family counts, identical outcomes or nonrepresentative sources can produce misleadingly narrow or degenerate intervals; they are not proof of certainty. The contrasts and language subsets are descriptive, without multiple-comparison correction. Do not use these intervals alone to promote a checkpoint or claim broad generalization.

## Limits

This metric checks finance structure and numeric values, not explanation correctness, grounded citations, Tamil quality or overall business performance. Report human-review coverage and explanation agreement alongside it. Metadata consistency does not verify the running server; preserve serving logs and exact checkpoint provenance.

The tests use synthetic fixtures. No model predictions, tuning gains or measured uncertainty were produced when this script was added. The historical 4-bit pilot remains a separate, unmatched six-family development result.
