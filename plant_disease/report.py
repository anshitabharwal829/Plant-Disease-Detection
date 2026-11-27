"""Turn predictions into table rows, CSV and text reports."""

from datetime import datetime

import pandas as pd

from .inference import LOW_CONFIDENCE
from .knowledge import get_info
from .labels import is_healthy, split_label


def result_row(filename: str, label: str, confidence: float) -> dict:
    crop, condition = split_label(label)
    if confidence < LOW_CONFIDENCE:
        status = "Uncertain"
    else:
        status = "Healthy" if is_healthy(label) else "Diseased"
    return {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "file": filename,
        "crop": crop,
        "condition": condition,
        "confidence_%": round(confidence * 100, 1),
        "status": status,
    }


def to_csv(rows: list[dict]) -> bytes:
    frame = pd.DataFrame(rows)
    if "file" in frame:
        # Stop spreadsheet programs treating an uploaded file name as a formula.
        frame["file"] = frame["file"].map(lambda v: "'" + v if v.startswith(("=", "+", "-", "@")) else v)
    return frame.to_csv(index=False).encode("utf-8")


def text_report(filename: str, ranked: list[tuple[str, float]]) -> str:
    label, confidence = ranked[0]
    row = result_row(filename, label, confidence)
    info = get_info(label)
    lines = [
        "PLANT DISEASE DETECTION REPORT",
        f"Date: {row['time']}",
        f"Image: {filename}",
        "",
        f"Crop: {row['crop']}",
        f"Prediction: {row['condition']} ({row['confidence_%']}% model confidence)",
        f"Status: {row['status']}",
        "",
        f"Cause: {info['cause']}",
        f"Symptoms: {info['symptoms']}",
        "Management:",
        *[f"  - {step}" for step in info["management"]],
        "",
        "Other candidates:",
        *[f"  - {' / '.join(split_label(name))}: {prob:.1%}" for name, prob in ranked[1:]],
        "",
        "This is an automated screening result. Confirm with a local agronomist before treating.",
    ]
    return "\n".join(lines) + "\n"
