# Review protocol

Randomize model names before presenting answers to reviewers. Score each dimension from 0 to 2.

| Dimension | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Evidence | Unsupported claims drive the conclusion | Mostly supported with an identifiable gap | Claims follow the packet and missing evidence is acknowledged |
| Reasoning | Wrong calculation or decision premise | Minor omission that affects interpretation | Correct operations, scope, units and uncertainty |
| Tamil | Unclear or wrong-language answer | Understandable with unnatural phrasing | Natural, clear, faithful Tamil |
| Actionability | Infeasible or generic action | Plausible action without decision criterion | Feasible test with metric, time window and decision rule |

Save reviewer identity, blinded system ID, row ID, scores and a supporting quote. Use a fluent Tamil reviewer for Tamil quality. Report the number reviewed and disagreement. A model judge may provide auxiliary scores labelled with its model and prompt, but human quality scores require human reviews.

Financial scoring checks strict JSON and units. Report formatting failures separately when analyzing errors. Compare paired results within case and language. Bootstrap by family, keeping every variant in its family. Freeze model selection before using the final holdout. Any inspected holdout errors become development knowledge for subsequent experiments.
