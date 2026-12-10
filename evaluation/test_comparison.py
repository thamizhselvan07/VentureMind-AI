"""Offline manifest fixtures; no model serving or inference."""
import copy
import hashlib
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from check_comparison import check
from evaluate import build_config

def configs():
    common=dict(model="Qwen/Qwen3.5-4B",revision="a"*40,runtime="fixture-runtime",
                quantization="fixture-q4",context_window=4096,reasoning_budget=0,
                chat_template_sha256="b"*64,prompts_sha256="c"*64,
                temperature=0,max_tokens=768,seed=42)
    result={}
    for mode in ("base","prompted","tuned"):
        prompt="" if mode=="base" else "fixture instruction"
        result[mode]=dict(common,mode=mode,system_prompt=prompt,
                          system_prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest())
    result["tuned"].update(model="fixture-tuned",revision="d"*40,
                           parent_model=common["model"],parent_revision=common["revision"])
    return result

class ComparisonChecks(unittest.TestCase):
    def test_complete_matching_metadata(self):
        self.assertTrue(check(configs())["configuration_consistent"])

    def test_missing_runtime_metadata_fails(self):
        for field in ("runtime","quantization","context_window","reasoning_budget"):
            data=configs()
            for c in data.values():
                c.pop(field)
            with self.subTest(field=field):
                self.assertFalse(check(data)["configuration_consistent"])

    def test_mismatched_conditions_fail(self):
        for field,value in (("quantization","fp16"),("prompts_sha256","e"*64),
                            ("seed",99),("context_window",8192)):
            data=configs()
            data["tuned"][field]=value
            with self.subTest(field=field):
                self.assertFalse(check(data)["configuration_consistent"])

    def test_wrong_parent_and_mutable_revision_fail(self):
        for field,value in (("parent_revision","e"*40),("revision","main")):
            data=configs()
            data["tuned"][field]=value
            with self.subTest(field=field):
                self.assertFalse(check(data)["configuration_consistent"])

    def test_invalid_decoding_values_fail_even_when_equal_across_arms(self):
        # Equal nonsense must not masquerade as matched decoding metadata.
        for field, values in (("temperature", (False, "0", -0.1, float("inf"), float("-inf"), float("nan"))),
                              ("seed", (False, "42", 42.0))):
            for value in values:
                data = configs()
                for config in data.values():
                    config[field] = value
                with self.subTest(field=field, value=value):
                    self.assertFalse(check(data)["configuration_consistent"])

    def test_boolean_numeric_equality_cannot_hide_mismatched_types(self):
        data = configs()
        data["tuned"]["temperature"] = False  # False == the other arms' zero
        self.assertFalse(check(data)["configuration_consistent"])
        data = configs()
        data["tuned"]["seed"] = 42.0  # Numerically equal, wrong payload type
        self.assertFalse(check(data)["configuration_consistent"])

    def test_finite_matching_fractional_temperature_remains_supported(self):
        data = configs()
        for config in data.values():
            config["temperature"] = 0.5
        self.assertTrue(check(data)["configuration_consistent"])

    def test_prompt_tampering_fails(self):
        data=configs()
        data["tuned"]["system_prompt"]="different instruction"
        self.assertFalse(check(data)["configuration_consistent"])

    def test_runner_records_actual_instruction_and_missing_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompts=Path(tmp)/"prompts"
            prompts.write_text('fixture')
            a=SimpleNamespace(model="model",revision="a"*40,endpoint="http://localhost",
                              mode="base",prompts=str(prompts))
            base=build_config(a)
            a.mode="prompted"
            prompted=build_config(a)
            a.mode="tuned"
            tuned=build_config(a)
            self.assertEqual(base["system_prompt"],"")
            self.assertEqual(prompted["system_prompt"],tuned["system_prompt"])
            self.assertIsNone(tuned["quantization"])
            self.assertEqual(base["prompts_sha256"],hashlib.sha256(b"fixture").hexdigest())
            self.assertFalse(check(dict(base=base,prompted=prompted,tuned=tuned))["configuration_consistent"])

if __name__ == "__main__":
    unittest.main()
