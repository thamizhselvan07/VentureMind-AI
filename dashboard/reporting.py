"""Shared V11 report API and the Hugging Face Space client."""
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from collections.abc import Callable

LANGUAGES = {"en": "English", "ta": "Tamil"}

# Adaption AutoScientist result for the completed V11 experiment.
V11_EXPERIMENT = {
    "version": "V11",
    "id": "41bf209a-4637-4f87-b257-79ae6b861f33",
    "status": "succeeded",
    "base_model": "Qwen/Qwen3.5-4B",
    "best_win_rate": 0.6856,
    "iterations_completed": 3,
    "max_iterations": 3,
}


URL_PATTERN = re.compile(r"""https?://[^\s<>\[\]{}"']+""", re.IGNORECASE)


def evidence_urls(text):
    return {match.rstrip(".,;:!?)") for match in URL_PATTERN.findall(text)}


GRADIO_LANGUAGES = {"en": "English", "ta": "தமிழ்"}


def is_gradio_endpoint(endpoint):
    return urlsplit(endpoint).path.endswith("/gradio_api/call/v2/generate_report")


def dashboard_data(endpoint, model, catalog):
    gradio = is_gradio_endpoint(endpoint)
    return {
        "configured": bool(endpoint),
        "model": model if endpoint else None,
        "sources": catalog,
        "experiment": V11_EXPERIMENT,
        "question_limit": 1200 if gradio else 2000,
        "evidence_limit": 2400 if gradio else 8000,
    }


def parse_brief(payload, catalog, endpoint, compose_evidence: Callable):
    if not isinstance(payload, dict):
        raise ValueError("Send a JSON object.")
    question = payload.get("question")
    language = payload.get("language", "en")
    evidence = payload.get("evidence", "")
    sources = payload.get("sources", [])
    gradio = is_gradio_endpoint(endpoint)
    question_limit = 1200 if gradio else 2000
    evidence_limit = 2400 if gradio else 8000
    if not isinstance(question, str) or not question.strip() or len(question.strip()) > question_limit:
        raise ValueError(f"Enter a question of 1 to {question_limit:,} characters.")
    if not isinstance(language, str) or language not in LANGUAGES:
        raise ValueError("Choose English or Tamil.")
    if not isinstance(evidence, str) or len(evidence) > evidence_limit:
        raise ValueError(f"Evidence must be text of up to {evidence_limit:,} characters.")
    if not isinstance(sources, list) or any(not isinstance(item, str) for item in sources):
        raise ValueError("Choose sources from the catalog.")
    combined = compose_evidence(evidence.strip(), sources, catalog)
    if gradio and len(combined) > evidence_limit:
        raise ValueError("Use fewer saved references or shorten your evidence to fit the V11 input limit.")
    return question.strip(), language, combined


def gradio_report(endpoint, question, language, evidence):
    request = Request(
        endpoint, headers={"Content-Type": "application/json"},
        data=json.dumps({"question": question, "language": GRADIO_LANGUAGES[language], "evidence": evidence}).encode(),
    )
    try:
        with urlopen(request, timeout=20) as response:
            event_id = json.load(response)["event_id"]
        if not isinstance(event_id, str) or not event_id.isascii() or not event_id.isalnum():
            raise ValueError("The model returned an invalid report job ID.")
        event_url = endpoint.replace("/gradio_api/call/v2/", "/gradio_api/call/", 1)
        with urlopen(event_url + "/" + event_id, timeout=65) as events:
            event_type = ""
            for raw_line in events:
                line = raw_line.decode("utf-8").rstrip()
                if line.startswith("event:"):
                    event_type = line.partition(":")[2].strip()
                elif line.startswith("data:") and event_type == "complete":
                    report = json.loads(line.partition(":")[2])[0]
                    if not isinstance(report, str) or not report.strip():
                        raise ValueError("The model returned no report text.")
                    if evidence_urls(report) - evidence_urls(evidence):
                        raise ValueError("The report included links absent from the supplied evidence.")
                    return report
                elif line.startswith("data:") and event_type == "error":
                    message = line.partition(":")[2].lower()
                    if "quota" in message or "zerogpu" in message:
                        raise ValueError("The free inference queue is unavailable. Try the Hugging Face demo while signed in.")
                    raise ValueError("The V11 Space could not finish the report. Try again shortly.")
    except HTTPError as exc:
        if exc.code == 429:
            raise ValueError("The V11 Space is busy. Try again shortly.") from exc
        raise
    raise ValueError("The V11 Space ended the request without returning a report.")
