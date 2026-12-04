"""Versioned citation-ID schema/membership check, not factual entailment.

For future evaluations that explicitly require a JSON `citations` array. Do not
apply retroactively to prompts that did not request this answer schema.
"""
import json
import re

SCORER_VERSION = "citation-id-validity-v1"
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}\Z")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("non-standard JSON number")


def check_citations(answer, supplied_source_ids, *, citation_required=True,
                    finish_reason=None):
    """Validate explicit cited IDs against a trusted packet manifest.

    `answer` is the raw generated JSON string. The supplied manifest must be
    authored separately from model output. IDs are case-sensitive; no fuzzy
    repair. Empty citations when optional yield pass=None (not applicable).
    A membership pass never establishes that cited evidence supports a claim.
    """
    if not isinstance(supplied_source_ids, list) or any(
        not isinstance(x, str) or not _ID.fullmatch(x) for x in supplied_source_ids
    ) or len(set(supplied_source_ids)) != len(supplied_source_ids):
        raise ValueError("Manifest requires a list of unique valid source IDs")
    if type(citation_required) is not bool:
        raise ValueError("citation_required must be boolean")
    result = dict(scorer_version=SCORER_VERSION, passed=False, status="invalid",
                  valid_unique_ids=0, total_unique_ids=0, unknown_ids=[],
                  errors=[], entailment="unmeasured", citation_coverage="unmeasured")
    if finish_reason != "stop":
        result["errors"].append("incomplete_or_unknown_completion")
    try:
        if not isinstance(answer, str):
            raise ValueError("answer_not_json_text")
        obj = json.loads(answer, object_pairs_hook=_unique_object,
                         parse_constant=_reject_constant)
        if not isinstance(obj, dict) or "citations" not in obj:
            raise ValueError("missing_citations_array")
        citations = obj["citations"]
        if not isinstance(citations, list) or any(
            not isinstance(x, str) or not _ID.fullmatch(x) for x in citations
        ):
            raise ValueError("malformed_citations_array")
        if len(set(citations)) != len(citations):
            result["errors"].append("duplicate_citation_ids")
        unique = set(citations)
        unknown = unique - set(supplied_source_ids)
        result.update(total_unique_ids=len(unique),
                      valid_unique_ids=len(unique) - len(unknown),
                      unknown_ids=sorted(unknown))
        if unknown:
            result["errors"].append("unknown_citation_ids")
        if not citations and citation_required:
            result["errors"].append("required_citation_missing")
        if not result["errors"]:
            result.update(passed=True if citations else None,
                          status="valid_ids" if citations else "not_applicable")
    except (ValueError, TypeError) as exc:
        result["errors"].append(str(exc))
    return result
