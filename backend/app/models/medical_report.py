"""
Medical report model - stores uploaded reports and their analysis.
"""
from sqlalchemy import (
    Column,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class ReportType(str, enum.Enum):
    """Supported medical report types."""
    LAB = "lab"
    ECG = "ecg"
    XRAY = "xray"
    CT_SCAN = "ct_scan"
    ULTRASOUND = "ultrasound"
    OTHER = "other"


class ReportStatus(str, enum.Enum):
    """Processing status of a report."""
    UPLOADED = "uploaded"       # Just uploaded, not processed
    PROCESSING = "processing"   # OCR/AI in progress
    ANALYZED = "analyzed"       # Analysis complete
    FAILED = "failed"           # Processing failed


class MedicalReport(BaseModel):
    """
    Stores uploaded medical reports and their AI-generated analysis.
    """
    __tablename__ = "medical_reports"

    # Owner
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # File metadata
    original_filename = Column(String(500), nullable=False)
    stored_filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=False)
    report_type = Column(
        SQLEnum(ReportType, native_enum=False, length=20),
        default=ReportType.OTHER,
        nullable=False,
    )

    # Processing
    status = Column(
        SQLEnum(ReportStatus, native_enum=False, length=20),
        default=ReportStatus.UPLOADED,
        nullable=False,
    )
    language = Column(String(20), nullable=False, default="en")

    # OCR output
    extracted_text = Column(Text, nullable=True)
    ocr_confidence = Column(String(20), nullable=True)

    # AI output
    summary = Column(Text, nullable=True)
    key_findings = Column(JSON, nullable=True)
    abnormal_values = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    disclaimer = Column(Text, nullable=True)
    raw_ai_response = Column(JSON, nullable=True)

    # Relationships
    user = relationship("User", back_populates="medical_reports")

    def __repr__(self) -> str:
        return (
            f"<MedicalReport(id={self.id}, user_id={self.user_id}, "
            f"type={self.report_type}, status={self.status})>"
        )