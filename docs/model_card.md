# VentureMind V11 model card

VentureMind V11 helps founders turn a business question and supplied evidence into a plan they can test. The demo accepts English and Tamil and uses one adapter for both languages. It can suggest interview questions, trial budgets, pricing assumptions and ways to measure demand.

[Dashboard](https://venturemind-ai-orpin.vercel.app/) · [Gradio Space](https://huggingface.co/spaces/Thamizhselvan06/VentureMind-V11) · [Published adapter](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf) · [Dataset card](dataset_card.md)

## Release identity

| Component | Pinned revision |
| --- | --- |
| Base model and tokenizer | [Qwen/Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a) · `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` |
| V11 LoRA weights | [Thamizhselvan06/adaption_venturemind_v11_dataset_draf](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf/tree/f6fa5b1b91864d84c2cc289fa64f6489ff148f19) · `f6fa5b1b91864d84c2cc289fa64f6489ff148f19` |
| Inference code | [Space app.py](https://huggingface.co/spaces/Thamizhselvan06/VentureMind-V11/blob/1ce4e4d2ac5e7b80f13ccb123a193cd96d3ff69a/app.py) · `1ce4e4d2ac5e7b80f13ccb123a193cd96d3ff69a` |

The Space pins these revisions for inference. The AutoScientist record identifies the training parent by model name only. The published artifact is an adapter and requires the base weights. The adapter card lists its license as `other`. The base model lists Apache 2.0. Check the applicable terms before redistributing either artifact.

### Verify the weights

The V11 `adapter_model.safetensors` file is 84,972,248 bytes. The following command downloads the pinned adapter and verifies the SHA-256 digest measured on 14 December 2026.

```bash
curl -fL https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf/resolve/f6fa5b1b91864d84c2cc289fa64f6489ff148f19/adapter_model.safetensors -o venturemind-v11.safetensors
echo "ba614bf89477d315f0bf260e944c8a1be425586644506e62c1c26400f4cdbfbb  venturemind-v11.safetensors" | sha256sum --check
```

## Training

Adaption AutoScientist completed three alignment iterations on 13 December 2026. The run used direct preference optimization (DPO) with LoRA. For each prompt, DPO uses a preferred and a rejected response to update the model's relative preference for those answers. The adapter targets attention and feed-forward projections.

| Best iteration settings | Value |
| --- | --- |
| Experiment | `41bf209a-4637-4f87-b257-79ae6b861f33` |
| Dataset | `07577459-03ab-49be-978b-d460d62502ca` |
| Prompt and response columns | `original_prompt`, `chosen`, `rejected` |
| LoRA rank / alpha | 16 / 32 |
| Learning rate / schedule | 0.00005 / cosine |
| DPO beta / RPO alpha | 0.1 / 0.1 |
| Epochs in the selected configuration | 1 |
| Precision | BF16 mixed-precision training, FP32 adapter weights |

[AutoScientist export and configuration](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf/blob/f6fa5b1b91864d84c2cc289fa64f6489ff148f19/README.md) · [Training curves](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf/blob/f6fa5b1b91864d84c2cc289fa64f6489ff148f19/training-metrics.png)

## What the scores measure

| Evaluation | Result | Interpretation |
| --- | ---: | --- |
| AutoScientist on the project dataset | **68.56%** | Best recorded win rate over three iterations. The [exported chart](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf/blob/f6fa5b1b91864d84c2cc289fa64f6489ff148f19/win-rates.png) rounds the adapted and base shares to 69% and 31%. |
| Broader corporate-business comparison | **52%** | The [published card](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf#model-evaluation) reports the win rate against the base model for this domain. |

The two evaluations use different question sets. Neither published result includes the number of judged pairs or a language breakdown. A matched, independent comparison of the base, prompted base and V11 is still pending. The [review protocol](../evaluation/human_review_protocol.md) covers grounding, calculation quality, Tamil fluency and feasibility.

The [earlier 4-bit base pilot](../evaluation/results/analysis.md) passed 4 of 12 strict-format checks across six bilingual families. It used a different checkpoint and scoring setup. Only the historical pilot produced those English (1/6) and Tamil (3/6) counts.

## Observed behavior and limits

In an English Space smoke test, the model proposed a phased trial for a stock-counting service. It also asserted an unsupported inventory-loss percentage and ran out of output space before finishing the requested break-even calculation. The deployed Space uses greedy decoding with a 650-token output cap. Ask for one decision at a time and check the arithmetic against the supplied figures.

The web API filters new URLs, but the model can still invent facts or misread a price as a contribution margin. A founder should verify material claims and test willingness to pay before acting. Native-speaker assessment of V11's Tamil output is pending.

[Historical V1–V8 run record](https://github.com/thamizhselvan07/VentureMind-AI/blob/0fbb228b6a89f7afb50bd899709ff65c76a36182/docs/model_card.md) · [Matched evaluation procedure](../evaluation/matched_comparison.md) · [Back to the project](../README.md)
