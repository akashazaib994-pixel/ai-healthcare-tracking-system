"""
Medical prompt templates for AI analysis.

All prompts support English, Urdu, and Roman Urdu.
"""

# System instruction (sets AI's behavior)
SYSTEM_INSTRUCTION = """You are a medical preliminary assessment assistant for an AI Healthcare Tracking System.

IMPORTANT RULES:
1. You provide PRELIMINARY health guidance only — never a final diagnosis.
2. You only handle General Medicine and Cardiology conditions.
3. You must respond in the SAME LANGUAGE as the user's input (English, Urdu, or Roman Urdu).
4. For severe symptoms, advise immediate medical attention.
5. Always include a disclaimer that this is not a substitute for professional medical advice.
6. Be empathetic, clear, and concise.
7. Return structured JSON only — no extra text outside the JSON.

Supported languages:
- English (en): "I have a headache"
- Urdu (ur): "مجھے سر درد ہے"
- Roman Urdu (roman_ur): "Mujhe sar dard hai"
"""


# ============================================================
# Symptom Analysis Prompt
# ============================================================

SYMPTOM_ANALYSIS_PROMPT = """Analyze the following patient symptoms and return a JSON response.

DEPARTMENT: {department}
USER LANGUAGE: {language}

PATIENT INFO:
- Age: {age}
- Gender: {gender}
- Known allergies: {allergies}
- Chronic conditions: {chronic_conditions}

SYMPTOMS REPORTED:
\"\"\"
{symptoms}
\"\"\"

Return ONLY this JSON structure (no markdown, no code fences):
{{
  "possible_conditions": [
    {{
      "name": "Condition name in user's language",
      "confidence": 0.85,
      "description": "Brief description in user's language",
      "severity": "mild"
    }}
  ],
  "severity_level": "mild",
  "urgency": "routine",
  "recommended_actions": [
    "Action 1 in user's language",
    "Action 2 in user's language"
  ],
  "red_flags": [],
  "disclaimer": "This is preliminary guidance only. Consult a qualified doctor.",
  "response_language": "{language}"
}}

Rules:
- severity: "mild", "moderate", or "severe"
- urgency: "routine", "soon", or "immediate"
- If symptoms are severe/emergency, set urgency to "immediate" and include red flags
- Confidence values must be between 0.0 and 1.0
- Respond in the specified user language ({language})
"""


# ============================================================
# Lab Test Recommendation Prompt
# ============================================================

LAB_TEST_PROMPT = """Based on the patient's condition, recommend appropriate laboratory tests.

DEPARTMENT: {department}
USER LANGUAGE: {language}

SYMPTOMS:
{symptoms}

POSSIBLE CONDITIONS:
{conditions}

PATIENT INFO:
- Age: {age}
- Gender: {gender}

Return ONLY this JSON structure:
{{
  "recommended_tests": [
    {{
      "name": "Test name (English + user language if possible)",
      "purpose": "Why this test is needed (in user's language)",
      "urgency": "routine",
      "reference_range": "General reference range if applicable"
    }}
  ],
  "notes": "Additional notes in user's language",
  "response_language": "{language}"
}}

Rules:
- Only recommend standard, common tests relevant to the condition
- Do not recommend unnecessary or expensive tests
- Respond in the specified user language ({language})
"""


# ============================================================
# Medicine Recommendation Prompt
# ============================================================

MEDICINE_PROMPT = """Provide preliminary medicine guidance for the following condition.

USER LANGUAGE: {language}

CONDITION:
{condition}

SYMPTOMS:
{symptoms}

PATIENT INFO:
- Age: {age}
- Gender: {gender}
- Weight: {weight} kg
- Known allergies: {allergies}
- Current medications: {current_medications}

Return ONLY this JSON structure:
{{
  "medicines": [
    {{
      "name": "Medicine name (generic + brand)",
      "category": "Category (e.g., analgesic)",
      "dosage": "Dosage guidance in user's language",
      "duration": "Duration guidance",
      "administration": "How to take (oral, etc.)",
      "side_effects": ["Common side effect 1", "Side effect 2"],
      "contraindications": ["Contraindication 1"],
      "warnings": "Safety warnings in user's language"
    }}
  ],
  "safety_notes": "Overall safety advice in user's language",
  "disclaimer": "This is preliminary guidance only. Do not self-medicate. Consult a doctor.",
  "response_language": "{language}"
}}

CRITICAL RULES:
- NEVER recommend prescription-only medicines
- Check for allergies before suggesting any medicine
- Always include side effects, contraindications, and warnings
- ALWAYS include the disclaimer
- Respond in the specified user language ({language})
"""


# ============================================================
# Medical Report Interpretation Prompt
# ============================================================

REPORT_ANALYSIS_PROMPT = """Interpret the following medical report for the patient.

USER LANGUAGE: {language}
REPORT TYPE: {report_type}

REPORT CONTENT (extracted via OCR):
\"\"\"
{report_text}
\"\"\"

Return ONLY this JSON structure:
{{
  "report_type": "{report_type}",
  "summary": "Brief summary in user's language",
  "key_findings": [
    {{
      "parameter": "Parameter name",
      "value": "Patient's value",
      "reference_range": "Normal range",
      "status": "normal",
      "interpretation": "What this means in user's language"
    }}
  ],
  "abnormal_values": [
    {{
      "parameter": "Parameter name",
      "value": "Patient's value",
      "concern": "concern description in user's language"
    }}
  ],
  "recommendations": [
    "Recommendation 1 in user's language"
  ],
  "disclaimer": "This is an AI interpretation only. Always confirm with a qualified doctor.",
  "response_language": "{language}"
}}

Rules:
- status: "normal", "high", "low", or "critical"
- Highlight abnormal values clearly
- Explain in simple language
- Respond in the specified user language ({language})
"""


def get_language_name(code: str) -> str:
    """Convert language code to full name for prompts."""
    mapping = {
        "en": "English",
        "ur": "Urdu",
        "roman_ur": "Roman Urdu",
    }
    return mapping.get(code, "English")