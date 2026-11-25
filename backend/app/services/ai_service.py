"""
AI service - handles communication with Google Gemini.
Uses a pluggable architecture so you can swap providers later.
"""
import json
import logging
import time
from typing import Any, Optional

from google import genai
from google.genai import types

from app.config import settings
from app.services.prompts import (
    LAB_TEST_PROMPT,
    MEDICINE_PROMPT,
    REPORT_ANALYSIS_PROMPT,
    SYMPTOM_ANALYSIS_PROMPT,
    SYSTEM_INSTRUCTION,
    get_language_name,
)

logger = logging.getLogger(__name__)

# ============================================================
# Initialize Gemini Client
# ============================================================

_gemini_client: Optional[genai.Client] = None

if settings.GEMINI_API_KEY:
    _gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
    logger.info("Gemini client configured")
else:
    logger.warning("GEMINI_API_KEY not set — AI features will fail")

# ============================================================
# AI Service
# ============================================================

class AIService:
    """Service class for AI-powered medical analysis."""

    @staticmethod
    def _get_client() -> genai.Client:
        """Get the configured Gemini client."""
        if _gemini_client is None:
            raise RuntimeError("Gemini client not configured. Set GEMINI_API_KEY in .env")
        return _gemini_client

    @staticmethod
    def _clean_json_response(text: str) -> str:
        """Strip markdown code fences if present."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()

    @staticmethod
    def _parse_json(text: str) -> dict[str, Any]:
        """Parse JSON from AI response, with fallback."""
        cleaned = AIService._clean_json_response(text)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI JSON: {e}")
            logger.error(f"Raw text: {text[:500]}")
            return {
                "error": "Failed to parse AI response",
                "raw": text,
            }

    @staticmethod
    def _call_gemini(prompt: str) -> str:
        """Call Gemini with a prompt and retry if the server is busy."""
        client = AIService._get_client()
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                    ),
                )
                return response.text
            except Exception as e:
                # If Google's server is busy (503), wait 2 seconds and retry
                if ("503" in str(e) or "UNAVAILABLE" in str(e)) and attempt < max_retries - 1:
                    logger.warning(
                        f"Gemini busy. Retrying in 2 seconds... "
                        f"(Attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(2)
                else:
                    raise e

    # ========================================================
    # 🛡️ GUARDRAIL: Is it a medical query?
    # ========================================================

    @staticmethod
    def is_medical_query(text: str) -> bool:
        """
        Checks if the user input is related to health/medical symptoms.
        Returns True if medical, False if it's a greeting or off-topic.
        """
        client = AIService._get_client()
        
        prompt = f"""You are a strict medical triage AI. 
Analyze the user's input and determine if it contains any health-related symptoms, diseases, or medical questions.

USER INPUT: "{text}"

Rules:
1. If the input is a greeting (e.g., "hello", "how are you"), random text, or off-topic (e.g., math, history), reply with ONLY the word: NO
2. If the input describes physical or mental symptoms (e.g., "I have a headache", "my chest hurts"), reply with ONLY the word: YES

Reply ONLY with YES or NO. No other text."""

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )
            answer = response.text.strip().upper()
            return "YES" in answer
        except Exception as e:
            logger.error(f"Guardrail check failed: {e}")
            # If the AI fails, assume it's medical to be safe
            return True

    # ========================================================
    # Symptom Analysis
    # ========================================================

    @staticmethod
    def analyze_symptoms(
        symptoms: str,
        department: str,
        language: str = "en",
        age: Optional[int] = None,
        gender: Optional[str] = None,
        allergies: Optional[str] = None,
        chronic_conditions: Optional[str] = None,
    ) -> dict[str, Any]:
        """Analyze symptoms and return possible conditions."""
        prompt = SYMPTOM_ANALYSIS_PROMPT.format(
            department=department,
            language=get_language_name(language),
            symptoms=symptoms,
            age=age or "Not provided",
            gender=gender or "Not provided",
            allergies=allergies or "None reported",
            chronic_conditions=chronic_conditions or "None reported",
        )

        logger.info(f"Analyzing symptoms for department={department}, lang={language}")
        text = AIService._call_gemini(prompt)
        return AIService._parse_json(text)

    # ========================================================
    # Lab Test Recommendation
    # ========================================================

    @staticmethod
    def recommend_lab_tests(
        symptoms: str,
        conditions: str,
        department: str,
        language: str = "en",
        age: Optional[int] = None,
        gender: Optional[str] = None,
    ) -> dict[str, Any]:
        """Recommend lab tests based on symptoms and conditions."""
        prompt = LAB_TEST_PROMPT.format(
            department=department,
            language=get_language_name(language),
            symptoms=symptoms,
            conditions=conditions,
            age=age or "Not provided",
            gender=gender or "Not provided",
        )

        logger.info(f"Recommending lab tests, lang={language}")
        text = AIService._call_gemini(prompt)
        return AIService._parse_json(text)

    # ========================================================
    # Medicine Recommendation
    # ========================================================

    @staticmethod
    def recommend_medicines(
        condition: str,
        symptoms: str,
        language: str = "en",
        age: Optional[int] = None,
        gender: Optional[str] = None,
        weight: Optional[float] = None,
        allergies: Optional[str] = None,
        current_medications: Optional[str] = None,
    ) -> dict[str, Any]:
        """Recommend preliminary medicines with safety info."""
        prompt = MEDICINE_PROMPT.format(
            language=get_language_name(language),
            condition=condition,
            symptoms=symptoms,
            age=age or "Not provided",
            gender=gender or "Not provided",
            weight=weight or "Not provided",
            allergies=allergies or "None reported",
            current_medications=current_medications or "None",
        )

        logger.info(f"Recommending medicines, lang={language}")
        text = AIService._call_gemini(prompt)
        return AIService._parse_json(text)

    # ========================================================
    # Medical Report Analysis
    # ========================================================

    @staticmethod
    def analyze_medical_report(
        report_text: str,
        report_type: str = "general",
        language: str = "en",
    ) -> dict[str, Any]:
        """Interpret a medical report."""
        prompt = REPORT_ANALYSIS_PROMPT.format(
            language=get_language_name(language),
            report_type=report_type,
            report_text=report_text[:8000],
        )

        logger.info(f"Analyzing medical report, type={report_type}, lang={language}")
        text = AIService._call_gemini(prompt)
        return AIService._parse_json(text)