"""
Medical report service - upload, OCR, and AI analysis.
"""
import logging
import uuid
from pathlib import Path
from typing import Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.medical_report import (
    MedicalReport,
    ReportStatus,
    ReportType,
)
from app.models.user import Language, User
from app.schemas.report import ReportAnalysisRequest
from app.services.ai_service import AIService
from app.services.ocr_service import OCRService

logger = logging.getLogger(__name__)


SUPPORTED_REPORT_TYPES = {
    "application/pdf": "pdf",
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/tiff": "tiff",
    "image/bmp": "bmp",
}


class ReportService:
    """Service for medical report handling."""

    @staticmethod
    def _get_upload_dir() -> Path:
        upload_dir = Path(settings.UPLOAD_DIR) / "reports"
        upload_dir.mkdir(parents=True, exist_ok=True)
        return upload_dir

    @staticmethod
    def _detect_report_type(filename: str) -> ReportType:
        name = filename.lower()
        if "ecg" in name or "ekg" in name:
            return ReportType.ECG
        if "xray" in name or "x-ray" in name or "chest" in name:
            return ReportType.XRAY
        if "ct" in name or "scan" in name:
            return ReportType.CT_SCAN
        if "ultrasound" in name or "echo" in name:
            return ReportType.ULTRASOUND
        if any(k in name for k in ["lab", "cbc", "lft", "kft", "lipid", "sugar", "blood"]):
            return ReportType.LAB
        return ReportType.OTHER

    @staticmethod
    async def upload_report(
        db: Session,
        user: User,
        file: UploadFile,
        report_type: Optional[ReportType] = None,
    ) -> MedicalReport:
        """Save uploaded report to disk and create DB record."""
        if file.content_type not in SUPPORTED_REPORT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Unsupported file type: {file.content_type}. "
                    f"Supported: PDF, JPG, JPEG, PNG, WEBP, TIFF, BMP"
                ),
            )

        file_bytes = await file.read()
        if len(file_bytes) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empty file",
            )

        max_size = settings.max_upload_size_bytes
        if len(file_bytes) > max_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Max: {settings.MAX_UPLOAD_SIZE_MB} MB",
            )

        upload_dir = ReportService._get_upload_dir()
        ext = SUPPORTED_REPORT_TYPES[file.content_type]
        unique_name = f"{user.id}_{uuid.uuid4().hex}.{ext}"
        file_path = upload_dir / unique_name

        with open(file_path, "wb") as f:
            f.write(file_bytes)

        detected_type = report_type or ReportService._detect_report_type(
            file.filename or ""
        )

        record = MedicalReport(
            user_id=user.id,
            original_filename=file.filename or "unknown",
            stored_filename=unique_name,
            file_path=str(file_path),
            file_size_bytes=len(file_bytes),
            mime_type=file.content_type,
            report_type=detected_type,
            status=ReportStatus.UPLOADED,
            language=user.preferred_language.value,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        logger.info(f"Report uploaded: id={record.id}, file={unique_name}")
        return record

    @staticmethod
    def analyze_report(
        db: Session,
        user: User,
        report_id: int,
        request: ReportAnalysisRequest,
    ) -> MedicalReport:
        """Run OCR + AI analysis on a report."""
        report = (
            db.query(MedicalReport)
            .filter(MedicalReport.id == report_id, MedicalReport.user_id == user.id)
            .first()
        )
        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found",
            )

        report.status = ReportStatus.PROCESSING
        db.commit()

        # OCR
        try:
            language_code = (
                request.language.value
                if request.language
                else user.preferred_language.value
            )
            tesseract_lang = "urd" if language_code == "ur" else "eng"

            extracted_text, ocr_conf = OCRService.extract_text(
                file_path=report.file_path,
                mime_type=report.mime_type,
                language=tesseract_lang,
            )
            report.extracted_text = extracted_text
            report.ocr_confidence = ocr_conf
            db.commit()
        except Exception as e:
            report.status = ReportStatus.FAILED
            db.commit()
            logger.error(f"OCR failed for report {report_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"OCR failed: {str(e)}",
            )

        if not extracted_text or len(extracted_text.strip()) < 10:
            report.status = ReportStatus.FAILED
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract sufficient text from the report.",
            )

        # AI analysis
        report_type = request.report_type or report.report_type
        try:
            ai_result = AIService.analyze_medical_report(
                report_text=extracted_text,
                report_type=report_type.value,
                language=language_code,
            )
        except Exception as e:
            report.status = ReportStatus.FAILED
            db.commit()
            logger.error(f"AI analysis failed for report {report_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI service temporarily unavailable. Please try again.",
            )

        report.summary = ai_result.get("summary")
        report.key_findings = ai_result.get("key_findings")
        report.abnormal_values = ai_result.get("abnormal_values", [])
        report.recommendations = ai_result.get("recommendations")
        report.disclaimer = ai_result.get("disclaimer")
        report.raw_ai_response = ai_result
        report.status = ReportStatus.ANALYZED
        report.language = language_code

        db.commit()
        db.refresh(report)

        logger.info(f"Report analyzed: id={report_id}")
        return report

    @staticmethod
    def list_user_reports(
        db: Session,
        user: User,
        limit: int = 20,
        offset: int = 0,
        status_filter: Optional[str] = None,
    ) -> tuple[int, list[MedicalReport]]:
        query = db.query(MedicalReport).filter(MedicalReport.user_id == user.id)
        if status_filter:
            query = query.filter(MedicalReport.status == status_filter)
        query = query.order_by(MedicalReport.created_at.desc())
        total = query.count()
        items = query.offset(offset).limit(limit).all()
        return total, items

    @staticmethod
    def get_report(db: Session, user: User, report_id: int) -> MedicalReport:
        report = (
            db.query(MedicalReport)
            .filter(MedicalReport.id == report_id, MedicalReport.user_id == user.id)
            .first()
        )
        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found",
            )
        return report

    @staticmethod
    def delete_report(db: Session, user: User, report_id: int) -> None:
        report = ReportService.get_report(db, user, report_id)
        try:
            file_path = Path(report.file_path)
            if file_path.exists():
                file_path.unlink()
        except Exception as e:
            logger.warning(f"Could not delete file {report.file_path}: {e}")
        db.delete(report)
        db.commit()