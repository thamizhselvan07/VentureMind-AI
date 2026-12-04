# Matched comparison provenance

Use evaluation/evaluate.py run separately for base, prompted and tuned. Existing command lines still run, but omitted provenance is recorded as null and cannot pass the comparison check.

Supply these additional options from verified serving configuration:
- --runtime: runtime build/version and relevant execution settings.
- --quantization: exact precision/quantization scheme and conversion settings.
- --context-window: effective server context limit.
- --reasoning-budget: effective server reasoning budget, including an explicit zero when disabled.
- --chat-template-sha256: hash of the exact serving template.
- --parent-model and --parent-revision: exact training parent for tuned runs.

--revision must identify the evaluated immutable checkpoint (40-character Git revision or 64-character SHA-256), not a mutable branch such as main. The base and prompted runs must use the same model and revision. The tuned parent must match them.

The runtime/context/reasoning options are provenance records, not commands that configure the inference server. Configure the server independently and preserve its launch arguments, effective settings and logs. The HTTP client continues to request temperature=0, max_tokens=768 and seed=42. Confirm the server honors these. Model-side defaults or a silently ignored seed can otherwise invalidate comparisons.

The runner saves the exact system instruction and its SHA-256. Base gets no system instruction; prompted and tuned get the same business blueprint. Prompt-file hashes identify supplied evidence and user instructions. A manifest output path is now exclusive so a previous configuration cannot be overwritten.

After all three runs, check:

    python evaluation/check_comparison.py --base outputs/base.config.json --prompted outputs/prompted.config.json --tuned outputs/tuned.config.json

The check rejects missing provenance, mismatched evidence/decoding/runtime/quantization/template/context/reasoning settings, changed system instructions, different base revisions and a mismatched tuned parent. It hashes the three input configuration files and exits nonzero when inconsistent.

A passing configuration_consistent flag is only consistency of recorded metadata. It does not verify operator identity, actual serving state, output completeness, license compatibility, checkpoint correctness or model quality. Score complete raw predictions against the same versioned keys, retain per-language/task denominators, human-review coverage, paired regression IDs and family-level uncertainty. Do not infer accuracy or promote a checkpoint from this check.

The historical community Q4_K_M pilot has an unverified exact upstream training-parent revision and is not a matched baseline for a future tuned comparison. Rerun the exact parent under matched settings before making a tuning improvement claim.
