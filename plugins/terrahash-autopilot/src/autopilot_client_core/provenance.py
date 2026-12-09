"""Provenance taken from tool results. Demo provider data is labeled as a fixture."""

from __future__ import annotations

from collections.abc import Mapping

from autopilot_client_core.jsonutil import JsonValue
from autopilot_client_core.models import ProvenanceReport

_FIXTURE_PROVIDERS = frozenset({"demo", "local-fixture"})


def _text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, bool | int | float):
        return str(value)
    return ""


def _units(arguments: Mapping[str, JsonValue], data: object) -> str:
    currency = arguments.get("currency")
    hashunit = arguments.get("hashunit")
    if isinstance(currency, str) and isinstance(hashunit, str) and currency and hashunit:
        if currency == "USD" and hashunit in {"PHS", "THS"}:
            return f"USD per {hashunit} per day"
        return f"{currency} per {hashunit}"
    if isinstance(data, dict):
        unit = data.get("unit")
        if isinstance(unit, str) and unit:
            return unit
    return "unspecified"


def _stale_text(value: object) -> str:
    """Missing freshness is unknown. Only an explicit boolean is true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return "unknown"


def _fixture_marker(*values: str) -> bool:
    """True for demo providers and explicit demo/fixture markers."""
    for value in values:
        lowered = value.lower()
        if value in _FIXTURE_PROVIDERS or "fixture" in lowered or lowered.startswith("demo:"):
            return True
    return False


def _from_insights(
    provenance: Mapping[str, JsonValue],
    arguments: Mapping[str, JsonValue],
    data: object,
    correlation_id: str,
) -> ProvenanceReport:
    provider = _text(provenance.get("provider"))
    endpoint = _text(provenance.get("source_endpoint"))
    source = provider if not endpoint else f"{provider} {endpoint}".strip()
    timestamp = _text(provenance.get("upstream_timestamp")) or _text(
        provenance.get("server_retrieved_at")
    )
    age = provenance.get("data_age_seconds")
    freshness = (
        f"age_seconds={_text(age) or 'unknown'}; stale={_stale_text(provenance.get('stale'))}"
    )
    data_mode: str = "fixture" if _fixture_marker(provider) else "unspecified"
    assumptions: list[str] = []
    if data_mode == "fixture":
        assumptions.append("demo adapter serves local fixtures; not a live upstream observation")
    return ProvenanceReport(
        source=source or "unspecified",
        timestamp=timestamp or "unspecified",
        units=_units(arguments, data),
        freshness=freshness,
        assumptions=assumptions,
        data_mode="fixture" if data_mode == "fixture" else "unspecified",
        correlation_id=correlation_id,
    )


def _from_evidence(
    payload: Mapping[str, JsonValue],
    arguments: Mapping[str, JsonValue],
    correlation_id: str,
) -> ProvenanceReport | None:
    evidence = payload.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        return None
    first = evidence[0]
    if not isinstance(first, dict):
        return None
    source = _text(first.get("source")) or "unspecified"
    source_version = _text(first.get("source_version"))
    timestamp = _text(first.get("observed_at")) or "unspecified"
    assumptions_raw = payload.get("assumptions")
    assumptions = (
        [item for item in assumptions_raw if isinstance(item, str)]
        if isinstance(assumptions_raw, list)
        else []
    )
    fixture = _fixture_marker(source, source_version)
    if fixture:
        assumptions.append("result is labeled as fixture data")
    return ProvenanceReport(
        source=source,
        timestamp=timestamp,
        units=_units(arguments, payload.get("metrics")),
        freshness=(
            "age_seconds="
            + (_text(first.get("data_age_seconds")) or "unknown")
            + "; stale="
            + _stale_text(first.get("stale"))
        ),
        assumptions=assumptions,
        data_mode="fixture" if fixture else "unspecified",
        correlation_id=correlation_id,
    )


def provenance_from(
    payload: JsonValue,
    arguments: Mapping[str, JsonValue],
    correlation_id: str,
) -> ProvenanceReport:
    """Read provenance fields when the result has them. Otherwise mark them unspecified."""
    if isinstance(payload, dict):
        nested = payload.get("provenance")
        if isinstance(nested, dict):
            return _from_insights(nested, arguments, payload.get("data"), correlation_id)
        evidence = _from_evidence(payload, arguments, correlation_id)
        if evidence is not None:
            return evidence
    return ProvenanceReport(
        source="unspecified",
        timestamp="unspecified",
        units=_units(arguments, None),
        freshness="unspecified",
        assumptions=[],
        data_mode="unspecified",
        correlation_id=correlation_id,
    )
