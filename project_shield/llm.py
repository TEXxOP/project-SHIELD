"""Shared Groq LLM client. Every agent calls these functions -- no duplicate clients."""

import json
import tempfile
import os
from openai import OpenAI
import httpx
from config import GROQ_API_KEY, GROQ_BASE_URL, TEXT_MODEL, WHISPER_MODEL


_client = None


def _get_client() -> OpenAI:
    """Create the API client lazily so a missing key becomes a recoverable UI error."""
    global _client
    if not GROQ_API_KEY:
        raise RuntimeError("Groq is not configured. Set GROQ_API_KEY and restart the app.")
    if _client is None:
        _client = OpenAI(
            base_url=GROQ_BASE_URL,
            api_key=GROQ_API_KEY,
            timeout=httpx.Timeout(30.0),
        )
    return _client


def chat_json(system_prompt: str, user_message: str) -> dict:
    """Send a chat request expecting JSON output. Returns parsed dict."""
    response = _get_client().chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.2,
        max_tokens=2048,
        response_format={"type": "json_object"},
    )
    raw = response.choices[0].message.content
    return json.loads(raw)


def chat_text(system_prompt: str, user_message: str) -> str:
    """Send a chat request expecting free-form text (markdown). Returns string."""
    response = _get_client().chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.3,
        max_tokens=4096,
    )
    return response.choices[0].message.content


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.wav") -> str:
    """Transcribe audio bytes using Groq Whisper. Returns transcript text."""
    # Whisper API requires a file-like object with a name
    suffix = os.path.splitext(filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio_file:
            transcription = _get_client().audio.transcriptions.create(
                model=WHISPER_MODEL,
                file=audio_file,
                response_format="text",
            )
        return transcription
    finally:
        os.unlink(tmp_path)
