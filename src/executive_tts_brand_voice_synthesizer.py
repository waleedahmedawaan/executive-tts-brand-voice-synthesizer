"""
Core computation asset for Executive TTS Brand Voice Synthesizer.

This module is dependency-light by design so it can run on a fresh local
workstation while still demonstrating the repository's central processing
pattern: validate structured inputs, normalize numeric signals, score the
operating state, and emit an auditable result payload.
"""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import asdict, dataclass
from typing import Iterable


PROJECT_NAME = "executive-tts-brand-voice-synthesizer"
PROJECT_TITLE = "Executive TTS Brand Voice Synthesizer"
CATEGORY = "Voice AI & Speech Synthesis"
PIPELINE_STAGES = ['Audio source intake', 'Signal normalization and segmentation', 'Acoustic or linguistic feature extraction', 'Model inference with confidence calibration', 'Policy gate and reviewer routing', 'Auditable production event export']
DATA_CONTRACT = ['request_id', 'audio_uri', 'language_hint', 'sample_rate_hz', 'channel_count', 'model_version', 'confidence_score', 'decision_state']
TARGET_METRICS = {'status': 'Optimized', 'portfolio_value': '$36,400 USD', 'headline_performance': 'MOS 4.62/5.00', 'spec_parameters': '412M TTS + vocoder stack', 'spec_latency': '142ms sentence synthesis', 'spec_training': '88 GPU hours', 'spec_loss': 'L = L_mel + 0.45 KL + L_adv'}
BASELINE_SIGNAL = [0.823, 0.583, 0.807, 1.037, 0.797, 0.662, 0.897, 0.656, 0.873, 1.111, 0.516, 0.729, 0.970, 0.730, 0.939, 0.829]


@dataclass(frozen=True)
class SignalWindow:
    entity_id: str
    values: list[float]
    source: str = "local-fixture"


@dataclass(frozen=True)
class ScoreReport:
    project_name: str
    entity_id: str
    source: str
    sample_count: int
    mean: float
    stdev: float
    stability_index: float
    risk_score: float
    quality_gate: str


def validate_contract(payload: dict[str, object]) -> list[str]:
    """Return missing fields for the documented project data contract."""
    return [field for field in DATA_CONTRACT if field not in payload]


def normalize(values: Iterable[float]) -> list[float]:
    series = [float(value) for value in values]
    if not series:
        raise ValueError("At least one numeric value is required.")

    lower = min(series)
    upper = max(series)
    spread = upper - lower
    if math.isclose(spread, 0.0):
        return [0.0 for _ in series]
    return [(value - lower) / spread for value in series]


def rolling_pairs(values: list[float]) -> list[tuple[float, float]]:
    if len(values) < 2:
        return []
    return list(zip(values, values[1:]))


def stability_index(values: list[float]) -> float:
    pairs = rolling_pairs(values)
    if not pairs:
        return 1.0
    deltas = [abs(next_value - current_value) for current_value, next_value in pairs]
    mean_delta = statistics.fmean(deltas)
    return round(max(0.0, 1.0 - mean_delta), 4)


def score_window(window: SignalWindow) -> ScoreReport:
    normalized = normalize(window.values)
    mean_value = statistics.fmean(normalized)
    stdev_value = statistics.pstdev(normalized) if len(normalized) > 1 else 0.0
    stability = stability_index(normalized)
    risk = round((0.65 * mean_value) + (0.25 * stdev_value) + (0.10 * (1.0 - stability)), 4)

    if risk >= 0.72:
        gate = "investigate"
    elif risk >= 0.45:
        gate = "watch"
    else:
        gate = "pass"

    return ScoreReport(
        project_name=PROJECT_NAME,
        entity_id=window.entity_id,
        source=window.source,
        sample_count=len(normalized),
        mean=round(mean_value, 4),
        stdev=round(stdev_value, 4),
        stability_index=stability,
        risk_score=risk,
        quality_gate=gate,
    )


def demo_payload() -> dict[str, object]:
    payload: dict[str, object] = {
        field: f"sample_{index:02d}"
        for index, field in enumerate(DATA_CONTRACT, start=1)
    }
    payload["project_name"] = PROJECT_NAME
    return payload


def run_demo() -> ScoreReport:
    missing = validate_contract(demo_payload())
    if missing:
        raise RuntimeError(f"Demo payload is missing contract fields: {missing}")

    window = SignalWindow(
        entity_id=f"{PROJECT_NAME}::fixture",
        values=BASELINE_SIGNAL,
    )
    return score_window(window)


if __name__ == "__main__":
    report = run_demo()
    print(json.dumps(asdict(report), indent=2, sort_keys=True))
