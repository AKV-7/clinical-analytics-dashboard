# Clinical Real-World Data Analytics Platform

A backend system for ingesting, storing, and analyzing structured clinical-style data using FastAPI, PostgreSQL, and SQLAlchemy.

## Features

- **Data Ingestion**: REST APIs for bulk insertion of clinical data (JSON/CSV)
- **Analytics**: Aggregated statistics and reporting endpoints
- **Relational Database**: Clean schema design with referential integrity
- **Docker Support**: Easy deployment with Docker Compose
- **Synthetic Data**: Script for generating 10K+ test records

## Tech Stack

- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic 2.0
- **Containerization**: Docker & Docker Compose

## Quick Start

### Prerequisites

- Docker Desktop installed and running
- Git

### 1. Clone and Setup

```bash
# Clone the repository
cd clinical-analytics-platform

# Copy environment file
cp .env.example .env
```

### 2. Start with Docker

```bash
# Build and start all services
docker-compose up --build

# The API will be available at http://localhost:8000
```

### 3. Access the API

- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Health Check
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Basic health check |
| GET | `/health/db` | Database connectivity check |

### Data Ingestion
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/ingest/patients` | Bulk insert patients |
| POST | `/api/v1/ingest/diagnoses` | Bulk insert diagnoses |
| POST | `/api/v1/ingest/treatments` | Bulk insert treatments |
| POST | `/api/v1/ingest/outcomes` | Bulk insert outcomes |
| POST | `/api/v1/ingest/upload-csv/{entity}` | Upload CSV file |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/patient-counts/gender` | Patients by gender |
| GET | `/api/v1/analytics/patient-counts/ethnicity` | Patients by ethnicity |
| GET | `/api/v1/analytics/patient-counts/age-group` | Patients by age group |
| GET | `/api/v1/analytics/diagnosis-distribution` | Top diagnoses by ICD code |
| GET | `/api/v1/analytics/treatment-summary` | Treatment type distribution |
| GET | `/api/v1/analytics/outcome-summary` | Outcome status distribution |
| GET | `/api/v1/analytics/cohort-stats` | Overall cohort statistics |
| GET | `/api/v1/analytics/time-series/diagnoses` | Diagnoses over time |
| GET | `/api/v1/analytics/summary` | Complete analytics summary |

## Data Models

```
Patient ──┬── Diagnosis ──── Treatment
          │                      │
          └── Treatment          │
          │                      │
          └── Outcome ───────────┘
```

### Entities
- **Patient**: Demographics (name, DOB, gender, ethnicity)
- **Diagnosis**: ICD-10 codes, severity, diagnosis date
- **Treatment**: Treatment type, medication, dosage, dates
- **Outcome**: Status (improved/stable/worsened/resolved), outcome type

## Generate Synthetic Data

```bash
# Generate 10,000 patients with related records
docker-compose exec app python scripts/generate_synthetic_data.py --patients 10000

# Or run locally
pip install -r requirements.txt
python scripts/generate_synthetic_data.py --patients 1000 --output-dir data
```

This creates:
- `patients.json` / `patients.csv`
- `diagnoses.json` / `diagnoses.csv`
- `treatments.json` / `treatments.csv`
- `outcomes.json` / `outcomes.csv`

## Running Tests

```bash
# Run all tests
docker-compose exec app pytest tests/ -v

# Run with coverage
docker-compose exec app pytest tests/ --cov=app --cov-report=html

# Run locally (requires test dependencies)
pytest tests/ -v
```

## Local Development (Without Docker)

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
set DATABASE_URL=postgresql://postgres:postgres@localhost:5432/clinical_analytics

# Run the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure

```
clinical-analytics-platform/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database connection
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── routers/             # API endpoints
│   └── services/            # Business logic
├── scripts/
│   └── generate_synthetic_data.py
├── tests/
│   ├── conftest.py
│   ├── test_ingestion.py
│   └── test_analytics.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Example Usage

### Ingest Patients

```bash
curl -X POST http://localhost:8000/api/v1/ingest/patients/json \
  -H "Content-Type: application/json" \
  -d '[
    {
      "first_name": "John",
      "last_name": "Doe",
      "date_of_birth": "1985-05-15",
      "gender": "Male",
      "ethnicity": "Caucasian"
    }
  ]'
```

### Query Analytics

```bash
# Get cohort statistics
curl http://localhost:8000/api/v1/analytics/cohort-stats

# Get diagnosis distribution
curl http://localhost:8000/api/v1/analytics/diagnosis-distribution?limit=10
```

## Data Disclaimer

This project uses **synthetic and publicly inspired clinical-style data** for educational and engineering purposes only. **No real patient data is used**.

## License

MIT License
