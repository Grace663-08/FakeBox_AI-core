from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

MODEL_BY_MEDIA = {
    "image": "commfor",
    "video": "dfdc-selim",
    "audio": "nes2net-x-itw",
}


class DetectorUnavailable(RuntimeError):
    pass


def _value(source: Any, name: str, default: Any = None) -> Any:
    if isinstance(source, dict):
        return source.get(name, default)
    return getattr(source, name, default)


@lru_cache(maxsize=3)
def _load(model_name: str) -> Any:
    try:
        import forensix
    except ImportError as error:
        raise DetectorUnavailable("The local open-source detector package is not installed yet.") from error
    try:
        return forensix.load(model_name, device=os.getenv("FAKEBOX_DEVICE", "cpu"))
    except Exception as error:
        raise DetectorUnavailable(f"Could not load the {model_name} detector. Its model weights may still need to download.") from error


def classify(path: Path, media_type: str) -> dict[str, Any]:
    model = MODEL_BY_MEDIA.get(media_type)
    if not model:
        raise DetectorUnavailable("This file type is not supported.")
    prediction = _load(model).predict(str(path))
    probability = _value(prediction, "fake_prob")
    if probability is None:
        raise DetectorUnavailable("The detector returned no AI-generation score for this file.")
    probability = float(probability)
    if probability >= 0.65:
        verdict = "LIKELY_AI_GENERATED"
    elif probability <= 0.35:
        verdict = "LIKELY_HUMAN_CREATED"
    else:
        verdict = "UNCERTAIN"
    return {
        "verdict": verdict,
        "ai_probability": round(probability * 100, 1),
        "model": model,
        "raw_label": _value(prediction, "label"),
        "segments": _value(prediction, "segment_fake_probs"),
        "scope": {
            "image": "Synthetic-image signals in the uploaded image.",
            "video": "Manipulated-face and deepfake-video signals; this is not a universal detector for every AI video generator.",
            "audio": "Synthetic or spoofed speech signals; music and non-speech audio may be unreliable.",
        }[media_type],
    }

