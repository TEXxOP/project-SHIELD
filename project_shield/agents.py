"""All 4 AI agents. Each is a single function that takes input and returns structured output.
All functions are wrapped with error handling -- the app never crashes on an API failure."""

import json
from PIL import Image
import io
import numpy as np
from llm import chat_json, chat_text
from config import SENTINEL_PROMPT, VISION_PROMPT, GRAPH_PROMPT, LEA_PROMPT


def _safe_json_call(system_prompt: str, user_message: str, fallback: dict) -> dict:
    """Wrapper that catches API/parsing errors and returns a graceful fallback."""
    try:
        return {**chat_json(system_prompt, user_message), "status": "ok"}
    except json.JSONDecodeError:
        return {**fallback, "status": "error", "error": "The model returned an invalid response. Please retry."}
    except Exception:
        # Deliberately do not reveal raw provider errors, credentials, or stack traces.
        return {**fallback, "status": "error", "error": "Analysis service is temporarily unavailable. Please retry or use manual review."}


# ---------------------------------------------------------------------------
# Agent 1: Digital Arrest Sentinel
# ---------------------------------------------------------------------------
_SENTINEL_FALLBACK = {
    "is_scam": False, "confidence_score": 0, "detected_tactics": [],
    "threat_level": "ERROR", "recommended_action": "MONITOR",
    "reasoning": "Analysis failed due to an error. Manual review required.",
}


def _low_signal_transcript(transcript: str) -> bool:
    """Keep casual greetings out of a high-stakes classifier."""
    words = transcript.split()
    scam_terms = ("arrest", "cbi", "police", "rbi", "otp", "transfer", "account", "upi", "bank", "ed", "customs")
    return len(words) < 8 and not any(term in transcript.lower() for term in scam_terms)

def run_sentinel(transcript: str) -> dict:
    """Analyze a transcript for digital arrest scam patterns."""
    if not transcript or not transcript.strip():
        return {**_SENTINEL_FALLBACK, "reasoning": "Empty transcript provided."}
    if _low_signal_transcript(transcript):
        return {
            **_SENTINEL_FALLBACK,
            "status": "low_signal",
            "threat_level": "LOW",
            "recommended_action": "MONITOR",
            "reasoning": "This input is too short or conversational to support a reliable scam assessment. Add the caller's claims, requests, and any payment instructions.",
        }
    return _safe_json_call(
        SENTINEL_PROMPT,
        f"Analyze this transcript:\n\n{transcript}",
        _SENTINEL_FALLBACK,
    )


# ---------------------------------------------------------------------------
# Agent 2: Forensic Vision Expert
# ---------------------------------------------------------------------------
def extract_image_features(image_bytes: bytes) -> dict:
    """Extract technical features from a currency note image using PIL.
    These features are fed to the LLM for analysis (no vision model needed).
    """
    img = Image.open(io.BytesIO(image_bytes))
    width, height = img.size
    aspect_ratio = round(width / height, 2) if height > 0 else 0

    # DPI (if available in EXIF)
    dpi = img.info.get("dpi", (72, 72))

    # Convert to RGB for analysis
    rgb = img.convert("RGB")
    arr = np.array(rgb)

    # Color channel statistics
    r_mean, g_mean, b_mean = arr[:, :, 0].mean(), arr[:, :, 1].mean(), arr[:, :, 2].mean()
    r_std, g_std, b_std = arr[:, :, 0].std(), arr[:, :, 1].std(), arr[:, :, 2].std()

    # Brightness and contrast
    gray = np.mean(arr, axis=2)
    brightness = float(gray.mean())
    contrast = float(gray.std())

    # Edge sharpness (Laplacian approximation via gradient magnitude)
    gy = np.diff(gray, axis=0)
    gx = np.diff(gray, axis=1)
    min_h = min(gy.shape[0], gx.shape[0])
    min_w = min(gy.shape[1], gx.shape[1])
    gradient_mag = np.sqrt(gy[:min_h, :min_w] ** 2 + gx[:min_h, :min_w] ** 2)
    edge_sharpness = float(gradient_mag.mean())

    # Dominant color
    pixels = arr.reshape(-1, 3)
    dominant = pixels.mean(axis=0).astype(int).tolist()

    return {
        "resolution": f"{width}x{height}",
        "width_px": width,
        "height_px": height,
        "aspect_ratio": aspect_ratio,
        "genuine_rs500_ratio": 2.27,
        "dpi": f"{dpi[0]}x{dpi[1]}",
        "color_means_rgb": [round(r_mean, 1), round(g_mean, 1), round(b_mean, 1)],
        "color_std_rgb": [round(r_std, 1), round(g_std, 1), round(b_std, 1)],
        "brightness": round(brightness, 1),
        "contrast": round(contrast, 1),
        "edge_sharpness": round(edge_sharpness, 2),
        "dominant_color_rgb": dominant,
        "file_size_kb": round(len(image_bytes) / 1024, 1),
        "mode": img.mode,
    }


_VISION_FALLBACK = {
    "screening_status": "INCONCLUSIVE", "confidence_score": 0, "failed_features": [],
    "passed_features": [], "forensic_notes": "Preliminary screening could not be completed. Human inspection is required.",
    "recommendation": "HUMAN_REVIEW",
}


def _plausible_note_geometry(features: dict) -> bool:
    """Reject obvious non-note photos before sending misleading signals to the LLM.

    Geometry is only a usability gate; it is not identity or authenticity detection.
    """
    return (
        features["width_px"] >= 400
        and features["height_px"] >= 180
        and 1.8 <= features["aspect_ratio"] <= 2.8
    )

def run_vision(image_bytes: bytes) -> dict:
    """Analyze a currency note image for counterfeit indicators.
    Extracts features via PIL, then sends to LLM for forensic analysis.
    """
    try:
        features = extract_image_features(image_bytes)
    except Exception:
        return {**_VISION_FALLBACK, "status": "error", "error": "The image could not be read. Upload a clear JPG, PNG, or WEBP image.",
                "extracted_features": {}}

    if not _plausible_note_geometry(features):
        return {
            **_VISION_FALLBACK,
            "status": "unsupported_input",
            "screening_status": "UNSUPPORTED_INPUT",
            "recommendation": "RETAKE_IMAGE",
            "forensic_notes": "This image does not have usable banknote-like dimensions. No authenticity conclusion was made; upload a flat, well-lit image of one note.",
            "extracted_features": features,
        }

    feature_text = "\n".join(f"- {k}: {v}" for k, v in features.items())
    prompt = f"Extracted image features from scanned currency note:\n\n{feature_text}"
    result = _safe_json_call(VISION_PROMPT, prompt, _VISION_FALLBACK)
    result["extracted_features"] = features
    return result


# ---------------------------------------------------------------------------
# Agent 3: Fraud Graph Intelligence
# ---------------------------------------------------------------------------
_GRAPH_FALLBACK = {
    "kingpin_node": "Unknown", "target_connected": False, "path_to_kingpin": [],
    "mule_accounts": [], "network_risk_score": 0, "cluster_count": 0,
    "network_summary": "Analysis failed. Manual graph review required.",
}

def run_graph_intel(network_csv_text: str, target_entity: str) -> dict:
    """Analyze a fraud network to find the kingpin and trace connections."""
    prompt = (
        f"Target entity to investigate: {target_entity}\n\n"
        f"Network data (CSV format - Source,Target relationships):\n\n{network_csv_text}"
    )
    return _safe_json_call(GRAPH_PROMPT, prompt, _GRAPH_FALLBACK)


# ---------------------------------------------------------------------------
# Agent 4: LEA Orchestrator
# ---------------------------------------------------------------------------
def run_orchestrator(
    sentinel_result: dict = None,
    vision_result: dict = None,
    graph_result: dict = None,
) -> str:
    """Generate a law enforcement intelligence dossier from all agent outputs.
    Accepts any combination of agent results (None if agent was not run).
    """
    evidence_parts = []

    if sentinel_result:
        evidence_parts.append(
            f"## Scam Detection Agent Output:\n```json\n"
            f"{_format_dict(sentinel_result)}\n```"
        )

    if vision_result:
        # Remove raw features from dossier to keep it clean
        vision_clean = {k: v for k, v in vision_result.items() if k != "extracted_features"}
        evidence_parts.append(
            f"## Counterfeit Detection Agent Output:\n```json\n"
            f"{_format_dict(vision_clean)}\n```"
        )

    if graph_result:
        evidence_parts.append(
            f"## Fraud Network Agent Output:\n```json\n"
            f"{_format_dict(graph_result)}\n```"
        )

    if not evidence_parts:
        return "No agent evidence available. Run at least one agent first."

    combined_evidence = "\n\n".join(evidence_parts)
    prompt = f"Generate the Intelligence Dossier based on this evidence:\n\n{combined_evidence}"

    try:
        return chat_text(LEA_PROMPT, prompt)
    except Exception:
        return (
            f"# DOSSIER TEMPORARILY UNAVAILABLE\n\n"
            f"The report-generation service is temporarily unavailable. Evidence already collected remains available below for qualified manual review. Please retry shortly.\n\n"
            f"## Raw Evidence\n\n{combined_evidence}"
        )


def _format_dict(d: dict) -> str:
    """Format a dict as indented JSON string for prompts."""
    return json.dumps(d, indent=2, ensure_ascii=False)
