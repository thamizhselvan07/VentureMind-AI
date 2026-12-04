# Checkpoint verification before release

Run the downloader only for an existing successful run:

    python training/download.py RUN_ID --output outputs/RUN_ID-checkpoint.tgz

The output path and its .manifest.json sibling must be new. The downloader reads every regular archive member, records byte lengths and SHA-256 hashes, and rejects truncated payloads, duplicate normalized paths, traversal/absolute paths and non-regular members such as links. It inspects bytes without extracting or executing archive contents. A standard ./ root directory is allowed.

A same-filesystem hard link places the inspected archive at its destination without overwriting an existing download. The manifest is written separately. If manifest writing fails after the archive is linked, the valid archive remains and the command fails; preserve it and resolve the manifest separately rather than overwriting it. This is not an atomic transaction across both files.

The manifest records run ID, archive hash, per-file hashes and weight-like filenames. It explicitly leaves model_load_verified and license_compatibility_verified false. A nonempty .bin or .safetensors name is only a candidate, not proof of valid model tensors.

Before Hugging Face/Kaggle publication:
1. Verify the run's exact base revision and exported adapter/model configuration. Check tokenizer/template compatibility and whether the artifact is an adapter or merged model.
2. Load the artifact in a compatible runtime without enabling unreviewed custom code. Record load logs, runtime versions and test prompts/outputs; compare predictions under the matched evaluation protocol.
3. Review the actual base, adapter/export, dataset and dependency licenses/terms for the intended distribution. Preserve required notices and document source identities. A LICENSE filename alone is not evidence of compatibility.
4. Record the verified checkpoint hash in the model card, along with measured evaluation results, coverage, limitations and known regressions. Do not mark publication ready while any verification is pending.
5. Publish only to the authorized accounts, then verify remote artifact hashes and access URLs.

No real checkpoint was downloaded or loaded when these safeguards were implemented. Tests use synthetic archives; they do not validate an Adaption export or grant license clearance.
