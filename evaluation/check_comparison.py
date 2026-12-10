"""Check recorded comparability, not actual server identity or model quality."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

MATCHED = ("runtime", "quantization", "context_window", "reasoning_budget",
           "chat_template_sha256", "prompts_sha256", "temperature", "max_tokens", "seed")
MODES = ("base", "prompted", "tuned")

def digest(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value))

def revision(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value))

def check(configs):
    errors = []
    if set(configs) != set(MODES):
        return dict(configuration_consistent=False, errors=["Exactly base, prompted and tuned are required"])
    for mode, config in configs.items():
        if config.get("mode") != mode:
            errors.append(f"{mode}: wrong mode")
        for field in MATCHED + ("model", "revision"):
            if config.get(field) is None or config.get(field) == "":
                errors.append(f"{mode}: missing {field}")
        if not revision(config.get("revision")):
            errors.append(f"{mode}: exact immutable revision required")
        for field in ("prompts_sha256", "chat_template_sha256", "system_prompt_sha256"):
            if not digest(config.get(field)):
                errors.append(f"{mode}: invalid {field}")
        prompt = config.get("system_prompt")
        if not isinstance(prompt, str) or hashlib.sha256(prompt.encode()).hexdigest() != config.get("system_prompt_sha256"):
            errors.append(f"{mode}: system prompt hash mismatch")
        for field in ("runtime", "quantization", "model"):
            if not isinstance(config.get(field), str) or config[field].strip().lower() in ("", "unknown", "unverified", "pending"):
                errors.append(f"{mode}: unresolved {field}")
        for field in ("context_window", "max_tokens"):
            if type(config.get(field)) is not int or config[field] <= 0:
                errors.append(f"{mode}: invalid {field}")
        if type(config.get("reasoning_budget")) is not int:
            errors.append(f"{mode}: explicit reasoning budget required")
        temperature = config.get("temperature")
        if (type(temperature) not in (int, float)
                or (type(temperature) is float and not math.isfinite(temperature))
                or temperature < 0):
            errors.append(f"{mode}: finite nonnegative numeric temperature required")
        # Python treats False == 0 and 42.0 == 42. Neither is a valid seed
        # record for this client, which sends an integer in its HTTP payload.
        if type(config.get("seed")) is not int:
            errors.append(f"{mode}: integer seed required")
    base, prompted, tuned = (configs[mode] for mode in MODES)
    for field in MATCHED:
        if not (base.get(field) == prompted.get(field) == tuned.get(field)):
            errors.append(f"Mismatched {field}")
    for field in ("model", "revision"):
        if base.get(field) != prompted.get(field):
            errors.append(f"Base and prompted differ in {field}")
    if tuned.get("parent_model") != base.get("model") or tuned.get("parent_revision") != base.get("revision"):
        errors.append("Tuned parent does not match exact base")
    if base.get("system_prompt") != "":
        errors.append("Base has a system instruction")
    if not prompted.get("system_prompt") or prompted.get("system_prompt") != tuned.get("system_prompt"):
        errors.append("Prompted and tuned must share a nonempty system instruction")
    return dict(configuration_consistent=not errors, errors=errors,
                limitation="Recorded metadata consistency only. Verify serving logs, checkpoint "
                           "identity, complete output IDs and human review separately. No accuracy "
                           "or model promotion is implied.")

def main():
    parser=argparse.ArgumentParser()
    for mode in MODES:
        parser.add_argument("--"+mode, required=True)
    args=parser.parse_args()
    configs={}
    hashes={}
    for mode in MODES:
        raw=Path(getattr(args,mode)).read_bytes()
        configs[mode]=json.loads(raw)
        hashes[mode]=hashlib.sha256(raw).hexdigest()
    result=check(configs)
    result["config_sha256"]=hashes
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["configuration_consistent"] else 1)

if __name__ == "__main__":
    main()
