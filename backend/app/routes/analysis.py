"""
Analysis routes - symptom analysis endpoints.
"""
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.symptom_analysis import Department
from app.models.user import Language, User
from app.schemas.analysis import (
    AnalysisStatisticsResponse,
    SymptomAnalysisListResponse,
    SymptomAnalysisRequest,
    SymptomAnalysisResponse,
    VoiceSymptomAnalysisResponse,
)
from app.services.analysis_service import AnalysisService
from app.services.speech_service import SpeechService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/analysis", tags=["Analysis"])


@router.post(
    "/symptoms",
    response_model=SymptomAnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analyze symptoms with AI",
    description=(
        "Submit symptoms (text) and receive AI-powered preliminary analysis. "
        "If department is set to 'auto', the AI detects the appropriate department "
        "(General Medicine or Cardiology). Response is generated in the user's "
        "preferred language (English, Urdu, or Roman Urdu)."
    ),
)
def analyze_symptoms(
    data: SymptomAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Analyze symptoms and store the result.

    - **symptoms**: Text describing the patient's symptoms (5+ characters)
    - **department**: `auto` (default), `general_medicine`, or `cardiology`
    - **language**: Optional. If not set, uses user's preferred_language
    """
    analysis = AnalysisService.analyze_symptoms(db, current_user, data)
    return SymptomAnalysisResponse.model_validate(analysis)


@router.post(
    "/symptoms/voice",
    response_model=VoiceSymptomAnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analyze symptoms from voice input",
    description=(
        "Upload an audio file describing symptoms. "
        "The audio is transcribed using Google Gemini, then analyzed "
        "through the standard AI symptom analysis pipeline. "
        "Supports English, Urdu, and Roman Urdu. "
        "Max file size: 10 MB. Supported formats: mp3, wav, m4a, ogg, webm, flac."
    ),
)
async def analyze_symptoms_voice(
    audio: UploadFile = File(..., description="Audio file of symptoms"),
    department: str = Form("auto"),
    language: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Analyze symptoms from a voice recording.

    - **audio**: Upload audio file (mp3, wav, m4a, ogg, webm, flac)
    - **department**: auto, general_medicine, or cardiology
    - **language**: Optional. Uses user preference if not set.
    """
    # Validate MIME type
    if not audio.content_type or not SpeechService.is_supported_audio(audio.content_type):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported audio format: {audio.content_type}. "
                "Supported: mp3, wav, m4a, ogg, webm, flac"
            ),
        )

    # Read file bytes
    audio_bytes = await audio.read()
    if len(audio_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty audio file",
        )

    # Size limit (10 MB)
    max_size = 10 * 1024 * 1024
    if len(audio_bytes) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Audio file too large. Max: 10 MB, got: {len(audio_bytes) / 1024 / 1024:.1f} MB",
        )

    # Determine language
    lang_code = language or current_user.preferred_language.value

    # Transcribe + detect language
    try:
        result = SpeechService.transcribe_and_analyze(
            audio_bytes=audio_bytes,
            mime_type=audio.content_type,
            language_hint=lang_code,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Transcription service error: {str(e)}",
        )

    transcription = result.get("transcription", "").strip()
    if not transcription or len(transcription) < 5:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not extract meaningful speech from audio. Please try again.",
        )

    # Determine department
    try:
        dept_enum = Department(department.lower())
    except ValueError:
        dept_enum = Department.AUTO

    # Build request for standard analysis
    analysis_request = SymptomAnalysisRequest(
        symptoms=transcription,
        department=dept_enum,
        language=Language(result.get("detected_language", lang_code))
        if result.get("detected_language") in [l.value for l in Language]
        else Language(lang_code),
    )

    # Run analysis
    analysis = AnalysisService.analyze_symptoms(db, current_user, analysis_request)

    return VoiceSymptomAnalysisResponse(
        transcription=transcription,
        detected_language=result.get("detected_language"),
        analysis=SymptomAnalysisResponse.model_validate(analysis),
    )


@router.get(
    "/symptoms",
    response_model=SymptomAnalysisListResponse,
    summary="List user's past symptom analyses",
    description=(
        "Returns the current user's past symptom analyses, newest first. "
        "Optional filters: department (general_medicine/cardiology), "
        "severity (mild/moderate/severe)."
    ),
)
def list_analyses(
    limit: int = Query(20, ge=1, le=100, description="Max results per page"),
    offset: int = Query(0, ge=0, description="Skip N results"),
    department: Optional[str] = Query(
        None,
        description="Filter by department: general_medicine or cardiology",
    ),
    severity: Optional[str] = Query(
        None,
        description="Filter by severity: mild, moderate, or severe",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List the current user's past symptom analyses.

    - **limit**: 1-100 (default: 20)
    - **offset**: Skip N results (for pagination)
    - **department**: Optional filter (general_medicine or cardiology)
    - **severity**: Optional filter (mild, moderate, severe)
    """
    total, items = AnalysisService.list_user_analyses(
        db,
        current_user,
        limit=limit,
        offset=offset,
        department=department,
        severity=severity,
    )
    return SymptomAnalysisListResponse(
        total=total,
        items=[SymptomAnalysisResponse.model_validate(a) for a in items],
    )


@router.get(
    "/symptoms/statistics",
    response_model=AnalysisStatisticsResponse,
    summary="Get analysis statistics",
    description=(
        "Returns counts of the current user's analyses, "
        "grouped by department and severity."
    ),
)
def get_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get statistics about the current user's analyses."""
    stats = AnalysisService.get_user_statistics(db, current_user)
    return AnalysisStatisticsResponse(**stats)


@router.get(
    "/symptoms/{analysis_id}",
    response_model=SymptomAnalysisResponse,
    summary="Get a specific analysis",
)
def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get one of the current user's past analyses by ID."""
    analysis = AnalysisService.get_analysis(db, current_user, analysis_id)
    return SymptomAnalysisResponse.model_validate(analysis)


@router.delete(
    "/symptoms/{analysis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an analysis",
)
def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete one of the current user's analyses."""
    AnalysisService.delete_analysis(db, current_user, analysis_id)