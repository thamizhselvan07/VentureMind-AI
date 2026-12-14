# VentureMind AI · V11

**Business planning in English and Tamil for first-time founders.**

[**Open the dashboard**](https://venturemind-ai-orpin.vercel.app/) · [**Try the Hugging Face Space**](https://huggingface.co/spaces/Thamizhselvan06/VentureMind-V11) · [**Explore the V11 adapter**](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf)

A founder in Chennai has ₹50,000 and three shop owners interested in a stock-counting service. **Is that enough demand to start?** VentureMind helps the founder calculate how many paid visits would cover costs and design a small trial before committing the budget.

V11 adapts **Qwen3.5-4B** with **Adaption AutoScientist**. The public release includes the LoRA weights, a working Gradio Space, a web dashboard with Markdown export and a bilingual evaluation suite.

## Try the same decision in two languages

Open the [dashboard](https://venturemind-ai-orpin.vercel.app/), choose a report language and paste one of these questions. Add the matching figures under **Supporting evidence**, then select **Generate report**. You can save the result with **Download Markdown**.

**English**

> I have ₹50,000 to start a stock-counting service for small shops in Chennai. First show how many paid visits would cover monthly costs. Then suggest a two-week test and a rule for deciding whether to continue.

**தமிழ்**

> சென்னையில் சிறு கடைகளின் சரக்கிருப்பைச் சரிபார்க்கும் சேவையை ₹50,000 முதலீட்டில் தொடங்க விரும்புகிறேன். மாதச் செலவை ஈடுகட்ட எத்தனை முறை கட்டணத்துக்குச் சேவை வழங்க வேண்டும் என்பதை முதலில் கணக்கிடுங்கள். இரண்டு வாரங்களில் தேவையை எப்படிச் சோதிப்பது? எந்த முடிவு கிடைத்தால் தொழிலைத் தொடரலாம்?

| Hypothetical evidence | தமிழ் |
| --- | --- |
| Monthly fixed costs are ₹6,500. Each visit earns ₹1,500 and costs ₹500. Three shop owners expressed interest. Nobody has paid yet. | மாதந்தோறும் நிலையான செலவு ₹6,500. ஒவ்வொரு முறை கடைக்குச் செல்லும்போதும் கிடைக்கும் கட்டணம் ₹1,500. அதற்கான செலவு ₹500. மூன்று கடைக்காரர்கள் ஆர்வம் தெரிவித்துள்ளனர். இதுவரை யாரும் பணம் செலுத்தவில்லை. |

**Check the answer by hand.** Each visit contributes ₹1,000. Six visits leave a ₹500 shortfall. **Seven paid visits** cover the monthly costs and leave ₹500. Three owners expressed interest, but the founder still has zero paid bookings. The trial should measure how many owners book at the quoted price.

**Try a price cut.** Change only the fee to ₹1,000. Each visit now contributes ₹500, so the founder needs **13 visits** a month. This gives you a quick way to check whether the model uses the figures you supplied in either language.

## Architecture

```mermaid
flowchart TB
    pairs["12,548 preference pairs"] --> train["Adaption AutoScientist"]
    train -->|DPO| adapter["V11 LoRA adapter"]
    adapter --> space["Hugging Face Space · Gradio on ZeroGPU"]
    base["Qwen3.5-4B"] --> space
    brief["Question + optional evidence"] --> ui["Vercel dashboard"]
    ui -->|POST /api/report| api["Flask API on Vercel"]
    api -->|Submit job| space
    space -->|Completed report| check["Check text and source URLs"]
    check --> report["Read or download Markdown"]
    classDef model fill:#d9f5eb,stroke:#2b8064,color:#123c32
    classDef web fill:#e7efff,stroke:#5075a9,color:#183a66
    class train,adapter,space model
    class ui,api,check,report web
```

The Space loads the base model and merges the adapter at startup. For each brief, the dashboard API validates the inputs, submits a Gradio job and reads its event stream. It rejects empty reports and URLs absent from the supplied evidence. A matching URL alone cannot verify a claim. The hosted app relies on the material you paste and does no live web research.

[Dashboard API](dashboard/vercel_app.py) · [Gradio client and checks](dashboard/reporting.py) · [Deployed inference code](https://huggingface.co/spaces/Thamizhselvan06/VentureMind-V11/blob/main/app.py)

## How V11 was trained and evaluated

A preference pair presents the same question with two candidate answers. For a service charging ₹650 per visit with ₹410 in variable costs, the preferred answer divides fixed costs by **₹240 contribution per visit**. The rejected answer divides by the full ₹650 fee. V11 uses direct preference optimization (DPO) to train on contrasts like this.

| Measure | Result | Scope |
| --- | ---: | --- |
| Best AutoScientist win rate | **68.56%** | Best of three completed iterations on the project dataset |
| Corporate-business win rate | **52%** | Separate domain comparison against the base model on the published model card |

Both figures measure preference wins. Independent English and Tamil task accuracy remains unmeasured. The repository includes **200 development prompts across 20 scenario families**, with 40 finance cases that have machine-checkable answers. The [model card](docs/model_card.md#observed-behavior-and-limits) documents an incomplete calculation and an unsupported claim from a live test.

[Model card and run details](docs/model_card.md) · [Data sources and checks](docs/dataset_card.md) · [Training curves](https://huggingface.co/Thamizhselvan06/adaption_venturemind_v11_dataset_draf/blob/f6fa5b1b91864d84c2cc289fa64f6489ff148f19/training-metrics.png) · [Review rubric](evaluation/rubric.md)

## Run locally

The local dashboard uses Python 3.12 and the standard library. The public V11 Space handles inference, so you can run the interface without downloading model weights.

```bash
git clone https://github.com/thamizhselvan07/VentureMind-AI.git
cd VentureMind-AI
export MODEL_NAME="VentureMind V11"
export MODEL_ENDPOINT="https://thamizhselvan06-venturemind-v11.hf.space/gradio_api/call/v2/generate_report"
python -m dashboard.server
```

Open [localhost on port 8080](http://127.0.0.1:8080). The local app also offers optional [historical references](research/evidence_catalog.json). The public dashboard accepts pasted evidence. Both send submitted text to the configured model.

<details>
<summary><strong>API and deployment</strong></summary>

The [live configuration endpoint](https://venturemind-ai-orpin.vercel.app/api/dashboard) reports the selected model, input limits and experiment metadata. It does not generate a report.

```bash
curl -sS http://127.0.0.1:8080/api/report \
  -H 'Content-Type: application/json' \
  -d '{"question":"How many visits cover monthly costs?","language":"en","evidence":"Fixed costs ₹6500 per month. Contribution ₹1000 per visit."}'
```

The API returns a JSON object with a `report` string. Use `en` or `ta`. V11 accepts up to 1,200 characters for the question and 2,400 for combined evidence. Requests share a ZeroGPU queue. If it is busy, open the [Space](https://huggingface.co/spaces/Thamizhselvan06/VentureMind-V11) directly and sign in.

**Vercel** serves the frontend and Flask API together. The [Python entrypoint](pyproject.toml) is `dashboard.vercel_app:app`. Set the two environment variables above in production. The deployment uses [vercel.json](vercel.json), [dashboard/reporting.py](dashboard/reporting.py), [dashboard/vercel_app.py](dashboard/vercel_app.py) and the HTML, CSS and JavaScript in [dashboard/static](dashboard/static).

**Self-hosting** works with the [Dockerfile](Dockerfile). To use the optional Railway configuration, deploy from the repository root and set the model variables there. For a separate static frontend, build from `dashboard/static` with `RAILWAY_API_ORIGIN` set to the API origin and set `FRONTEND_ORIGIN` on the server to the HTTPS frontend origin. Omit trailing slashes.

The local server can also connect to an OpenAI-compatible chat completions URL. Set `MODEL_NAME` to that server's model identifier and keep any required `MODEL_API_KEY` on the server. Restrict access and set a spending limit before connecting a metered provider.

</details>

## Verify the project

Run these checks from the repository root. They use local data and simulated inference responses.

```bash
python scripts/validate.py
python -m unittest test_app
python -m unittest discover -s evaluation
python -m unittest discover -s training
```

The [evaluation suite](evaluation/evaluate.py) checks structured finance answers, including value, unit and completion status. Human review covers reasoning, evidence, Tamil fluency and whether a proposed experiment would help a founder make a decision. For a controlled comparison, serve the base, prompted base and V11 under matched conditions.

[Comparison protocol](evaluation/matched_comparison.md) · [Paired analysis](evaluation/paired_report.md) · [Human review guide](evaluation/human_review_protocol.md) · [Evaluation notebook](notebooks/inference.ipynb)
