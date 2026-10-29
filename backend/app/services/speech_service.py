"""
Speech-to-text service using Google Gemini multimodal capabilities.

Gemini can directly process audio files (mp3, wav, m4a, etc.)
and return transcription + understanding.
"""
import logging
from typing import Any, Optional

from google.genai import types

from app.config import settings
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


# Gemini-supported audio MIME types
SUPPORTED_AUDIO_TYPES = {
    "audio/mpeg": "mp3",
    "audio/mp3": "mp3",
    "audio/wav": "wav",
    "audio/x-wav": "wav",
    "audio/mp4": "m4a",
    "audio/m4a": "m4a",
    "audio/x-m4a": "m4a",
    "audio/ogg": "ogg",
    "audio/webm": "webm",
    "audio/flac": "flac",
    "video/webm": "webm",
}


class SpeechService:
    """Service for speech-to-text using Gemini multimodal."""

    @staticmethod
    def is_supported_audio(mime_type: str) -> bool:
        """Check if the audio MIME type is supported."""
        return mime_type.lower() in SUPPORTED_AUDIO_TYPES

    @staticmethod
    def transcribe_audio(
        audio_bytes: bytes,
        mime_type: str,
        language_hint: Optional[str] = None,
    ) -> str:
        """
        Transcribe audio bytes into text using Gemini.

        Args:
            audio_bytes: Raw audio file bytes
            mime_type: MIME type of the audio (e.g., "audio/wav")
            language_hint: Optional language code ("en", "ur", "roman_ur")

        Returns:
            Transcribed text

        Raises:
            ValueError: If audio MIME type is not supported
            RuntimeError: If transcription fails
        """
        if not SpeechService.is_supported_audio(mime_type):
            raise ValueError(
                f"Unsupported audio format: {mime_type}. "
                f"Supported: {list(SUPPORTED_AUDIO_TYPES.keys())}"
            )

        client = AIService._get_client()

        # Language instruction
        lang_instructions = {
            "en": "The audio is likely in English. Transcribe exactly.",
            "ur": "The audio is likely in Urdu (Urdu script). Transcribe in Urdu script.",
            "roman_ur": "The audio is likely in Roman Urdu (Urdu spoken but Latin letters). Transcribe in Roman Urdu.",
        }
        lang_hint_text = lang_instructions.get(
            language_hint or "en",
            "Detect the language automatically and transcribe exactly as spoken.",
        )

        transcription_prompt = f"""You are a medical transcription assistant.

{lang_hint_text}

TASK:
1. Transcribe the audio EXACTLY as spoken (preserve language and script).
2. The audio will contain medical symptoms described by a patient.
3. Do NOT translate, summarize, or add interpretation.
4. Return ONLY the transcribed text — no extra commentary.

Begin transcription:"""

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=[
                    types.Part.from_bytes(
                        data=audio_bytes,
                        mime_type=mime_type,
                    ),
                    transcription_prompt,
                ],
            )
            transcription = response.text.strip()
            logger.info(f"Transcribed {len(audio_bytes)} bytes -> {len(transcription)} chars")
            return transcription

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise RuntimeError(f"Failed to transcribe audio: {str(e)}")

    @staticmethod
    def transcribe_and_analyze(
        audio_bytes: bytes,
        mime_type: str,
        language_hint: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Transcribe audio and immediately get symptom analysis.

        This is a one-shot call to Gemini: audio → symptoms understanding.

        Returns:
            dict with "transcription" and "detected_language"
        """
        if not SpeechService.is_supported_audio(mime_type):
            raise ValueError(f"Unsupported audio format: {mime_type}")

        client = AIService._get_client()

        prompt = """You are a medical transcription + language detection assistant.

TASK:
1. Listen to the audio.
2. Transcribe it EXACTLY as spoken (preserve script: English, Urdu, or Roman Urdu).
3. Detect the language.

Return ONLY this JSON (no markdown, no code fences):
{
  "transcription": "the exact transcribed text here",
  "detected_language": "en",
  "confidence": 0.95
}

Language codes:
- "en" = English
- "ur" = Urdu (Urdu script: اردو)
- "roman_ur" = Roman Urdu (Urdu in Latin letters: mujhe bukhar hai)

Begin:"""

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=[
                    types.Part.from_bytes(
                        data=audio_bytes,
                        mime_type=mime_type,
                    ),
                    prompt,
                ],
            )

            text = response.text.strip()
            # Clean markdown if present
            if text.startswith("```json"):
                text = text[7:]
            elif text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()

            import json
            result = json.loads(text)

            # Override detected language if hint was provided
            if language_hint:
                result["detected_language"] = language_hint

            logger.info(
                f"Audio processed: {len(audio_bytes)} bytes, "
                f"lang={result.get('detected_language')}, "
                f"chars={len(result.get('transcription', ''))}"
            )
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse transcription JSON: {e}")
            raise RuntimeError("Failed to parse transcription response")
        except Exception as e:
            logger.error(f"Audio processing failed: {e}")
            raise RuntimeError(f"Failed to process audio: {str(e)}")