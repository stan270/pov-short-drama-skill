#!/usr/bin/env python3
"""Generate pure instrumental BGM tracks using Google Gemini Lyria 3.5 (v1beta)."""

import argparse
import base64
from pathlib import Path
from dotenv import load_dotenv
from google import genai


DEFAULT_PROMPT = (
    "Pure instrumental Japanese slice-of-life romance film score, strictly no vocals, "
    "no singing, no humming, no spoken words. Duration around 90 seconds, 86 BPM, warm major key. "
    "Warm fingerstyle acoustic guitar and bright light electric piano with subtle brushed percussion, "
    "clean transparent mix with generous mid-range space for soft spoken dialogue."
)


def extract_audio_bytes(interaction):
    audio = getattr(interaction, "output_audio", None)
    if audio and getattr(audio, "data", None):
        data = audio.data
        return (
            base64.b64decode(data) if isinstance(data, str) else bytes(data),
            getattr(audio, "mime_type", "audio/mpeg"),
        )
    for step in getattr(interaction, "steps", None) or []:
        for item in getattr(step, "content", None) or []:
            if getattr(item, "type", None) == "audio" or getattr(item, "mime_type", "").startswith("audio/"):
                data = getattr(item, "data", None)
                if data:
                    return (
                        base64.b64decode(data) if isinstance(data, str) else bytes(data),
                        getattr(item, "mime_type", "audio/mpeg"),
                    )
    return None, None


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Generate pure instrumental BGM with Lyria 3.5.")
    parser.add_argument("--out", required=True, help="Output MP3 file path")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Instrumental music generation prompt")
    args = parser.parse_args()

    out_path = Path(args.out)
    client = genai.Client(http_options={"api_version": "v1beta"})
    print(f"Calling lyria-3.5 (api_version=v1beta) -> {out_path}...", flush=True)
    interaction = client.interactions.create(model="lyria-3.5", input=args.prompt)
    raw_bytes, mime = extract_audio_bytes(interaction)
    if not raw_bytes:
        raise RuntimeError(f"No audio returned; output_text={getattr(interaction, 'output_text', None)}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(raw_bytes)
    print(f"Saved {out_path} ({len(raw_bytes)} bytes, mime={mime})", flush=True)


if __name__ == "__main__":
    main()
