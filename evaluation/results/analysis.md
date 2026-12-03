# Base development pilot

The quantized Qwen3.5-4B checkpoint passed 4 of 12 strict structured-answer checks. English passed 1 of 6 and Tamil passed 3 of 6. These results come from six bilingual scenario pairs and apply to the recorded quantized checkpoint. The original checkpoint revision behind the community conversion is unverified.

Five English answers used a field other than value. The conversion and repeat-purchase answers have the expected value under another key. Other failures include arithmetic mistakes or disagreement between the structured value and explanation. The Tamil repeat-purchase answer passes the null-value check, but its explanation incorrectly identifies the missing information. The scorer checks presence of a reason and does not validate its meaning.

A 4/12 score therefore measures a narrow combination of formatting and answer correctness. It cannot establish overall business quality or Tamil fluency. Fine-tuned results, matched prompted-base results and independent human scores remain pending.
