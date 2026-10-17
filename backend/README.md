# AI Healthcare Tracking System — Backend

AI-powered backend for the AI Healthcare Tracking System (General Medicine & Cardiology).

**Developer:** Akasha Zaib (Roll No: 13652)  
**Session:** 2023-2026  
**University:** Abbottabad University of Science & Technology

---

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL 15
- **ORM:** SQLAlchemy 2.0
- **Migrations:** Alembic
- **AI:** Google Gemini API (free tier)
- **OCR:** Tesseract + Poppler
- **Auth:** JWT (bcrypt hashed passwords)
- **Testing:** pytest

---

## Supported Languages

- English (`en`)
- Urdu (`ur`)
- Roman Urdu (`roman_ur`)

---

## Features

### Authentication & Profiles
- User registration (email or phone)
- Login with JWT tokens
- Password change
- User profile management
- Medical profile (age, gender, weight, blood group, allergies, etc.)

### AI Analysis
- **Symptom analysis** — text or voice input, auto-detects department, multilingual
- **Lab test recommendations** — based on symptoms
- **Medicine recommendations** — safety-aware (checks allergies)
- **Medical report analysis** — OCR + AI interpretation

### Data Management
- Full history for all analyses
- Filters by department, severity, status
- Statistics endpoints
- Secure file storage

---

## Project Structure
backend/
├── app/
│ ├── main.py # FastAPI app
│ ├── config.py # Settings
│ ├── database.py # DB connection
│ ├── models/ # SQLAlchemy models
│ ├── schemas/ # Pydantic schemas
│ ├── routes/ # API endpoints
│ ├── services/ # Business logic
│ └── utils/ # Utilities
├── alembic/ # Migrations
├── tests/ # pytest tests
└── requirements.txt

---

## Setup

### 1. Prerequisites
- Python 3.12+
- PostgreSQL 15+
- Tesseract OCR (v5.x)
- Poppler (for PDF → image)

### 2. Install Dependencies
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt