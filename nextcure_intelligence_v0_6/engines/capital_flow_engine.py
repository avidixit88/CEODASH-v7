"""Capital-flow interpretation engine built on channel summaries."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from engines.channel_engine import ChannelSummary


@dataclass(frozen=True)
class CapitalFlowSummary:
    strongest_channel: str
    weakest_channel: str
    adc_posture: str
    ovarian_posture: str
    divergence_note: str


def _score(channel: ChannelSummary) -> float:
    vals = []
    for value, weight in [(channel.avg_5d, 0.45), (channel.avg_30d, 0.35), (channel.avg_90d, 0.20)]:
        if value is not None and not pd.isna(value):
            vals.append(float(value) * weight)
    return round(sum(vals), 2) if vals else float("nan")


def _posture(score: float) -> str:
    if pd.isna(score):
        return "Unavailable"
    if score >= 5:
        return "Strong Inflow"
    if score >= 1.5:
        return "Constructive Inflow"
    if score <= -5:
        return "Broad Outflow"
    if score <= -1.5:
        return "Selective Outflow"
    return "Balanced"


def build_capital_flow_table(channels: list[ChannelSummary]) -> pd.DataFrame:
    rows = []
    for channel in channels:
        score = _score(channel)
        rows.append({
            "Channel": channel.label,
            "Capital Score": score if not pd.isna(score) else None,
            "Posture": _posture(score),
            "5D Avg %": channel.avg_5d,
            "30D Avg %": channel.avg_30d,
            "90D Avg %": channel.avg_90d,
            "Best 5D": channel.best_ticker or "N/A",
            "Weakest 5D": channel.worst_ticker or "N/A",
        })
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values("Capital Score", ascending=False, na_position="last").reset_index(drop=True)


def summarize_capital_flow(channels: list[ChannelSummary], flow_table: pd.DataFrame) -> CapitalFlowSummary:
    if flow_table.empty:
        return CapitalFlowSummary("Unavailable", "Unavailable", "Unavailable", "Unavailable", "No channel data available.")
    strongest = str(flow_table.iloc[0]["Channel"])
    weakest = str(flow_table.iloc[-1]["Channel"])
    channel_by_key = {c.channel: c for c in channels}
    adc = channel_by_key.get("adc_capital_flow")
    ovarian = channel_by_key.get("ovarian_cancer")
    adc_score = _score(adc) if adc else float("nan")
    ovarian_score = _score(ovarian) if ovarian else float("nan")
    adc_posture = _posture(adc_score)
    ovarian_posture = _posture(ovarian_score)
    divergence_note = "Capital flow is broadly aligned across monitored channels."
    if adc and ovarian and adc_score - ovarian_score >= 4:
        divergence_note = "ADC capital flow is stronger than the ovarian-specific lane, suggesting modality appetite may be leading indication-specific momentum."
    elif adc and ovarian and ovarian_score - adc_score >= 4:
        divergence_note = "Ovarian cancer momentum is stronger than the broader ADC lane, suggesting indication-specific investor interest."
    return CapitalFlowSummary(strongest, weakest, adc_posture, ovarian_posture, divergence_note)


def build_capital_flow_insights(summary: CapitalFlowSummary) -> list[str]:
    return [
        f"Strongest capital-flow lane: {summary.strongest_channel}.",
        f"Weakest capital-flow lane: {summary.weakest_channel}.",
        f"ADC posture: {summary.adc_posture}; ovarian posture: {summary.ovarian_posture}.",
        summary.divergence_note,
    ]
