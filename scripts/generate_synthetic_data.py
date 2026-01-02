"""
Synthetic Clinical Data Generator

Generates realistic synthetic clinical-style data for testing and development.
This script creates 10,000+ patient records with associated diagnoses, treatments, and outcomes.

Usage:
    python scripts/generate_synthetic_data.py [--patients N] [--output-dir DIR]

Output:
    - patients.json / patients.csv
    - diagnoses.json / diagnoses.csv
    - treatments.json / treatments.csv
    - outcomes.json / outcomes.csv
"""

import argparse
import json
import csv
import random
import uuid
from datetime import date, timedelta
from pathlib import Path
from faker import Faker

fake = Faker()

# Common ICD-10 codes for synthetic data
ICD_CODES = [
    ("E11.9", "Type 2 diabetes mellitus without complications"),
    ("I10", "Essential hypertension"),
    ("J06.9", "Acute upper respiratory infection"),
    ("M54.5", "Low back pain"),
    ("F32.9", "Major depressive disorder, single episode"),
    ("K21.0", "Gastroesophageal reflux disease with esophagitis"),
    ("J45.909", "Unspecified asthma, uncomplicated"),
    ("M79.3", "Panniculitis, unspecified"),
    ("R10.9", "Unspecified abdominal pain"),
    ("N39.0", "Urinary tract infection, site not specified"),
    ("J02.9", "Acute pharyngitis, unspecified"),
    ("H10.9", "Unspecified conjunctivitis"),
    ("L30.9", "Dermatitis, unspecified"),
    ("R05", "Cough"),
    ("G43.909", "Migraine, unspecified, not intractable"),
    ("K59.00", "Constipation, unspecified"),
    ("M25.50", "Pain in unspecified joint"),
    ("R51", "Headache"),
    ("B34.9", "Viral infection, unspecified"),
    ("J00", "Acute nasopharyngitis (common cold)"),
]

TREATMENT_TYPES = [
    "Medication",
    "Physical Therapy",
    "Surgery",
    "Counseling",
    "Lifestyle Modification",
    "Monitoring",
    "Vaccination",
    "Rehabilitation",
]

MEDICATIONS = [
    "Metformin 500mg",
    "Lisinopril 10mg",
    "Atorvastatin 20mg",
    "Omeprazole 20mg",
    "Amlodipine 5mg",
    "Ibuprofen 400mg",
    "Acetaminophen 500mg",
    "Amoxicillin 500mg",
    "Azithromycin 250mg",
    "Prednisone 10mg",
    "Albuterol Inhaler",
    "Sertraline 50mg",
    "Fluoxetine 20mg",
    "Gabapentin 300mg",
    "Hydrochlorothiazide 25mg",
]

GENDERS = ["Male", "Female", "Other"]
ETHNICITIES = ["Caucasian", "African American", "Hispanic", "Asian", "Native American", "Pacific Islander", "Other"]
SEVERITIES = ["mild", "moderate", "severe"]
OUTCOME_STATUSES = ["improved", "stable", "worsened", "resolved"]
OUTCOME_TYPES = ["Follow-up Assessment", "Treatment Completion", "Symptom Review", "Lab Results", "Imaging Review"]


def generate_patients(count: int) -> list[dict]:
    """Generate synthetic patient records."""
    patients = []
    for _ in range(count):
        birth_date = fake.date_of_birth(minimum_age=1, maximum_age=95)
        patient = {
            "id": str(uuid.uuid4()),
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "date_of_birth": birth_date.isoformat(),
            "gender": random.choice(GENDERS),
            "ethnicity": random.choice(ETHNICITIES),
        }
        patients.append(patient)
    return patients


def generate_diagnoses(patients: list[dict], avg_per_patient: float = 2.5) -> list[dict]:
    """Generate synthetic diagnosis records for patients."""
    diagnoses = []
    for patient in patients:
        num_diagnoses = max(1, int(random.gauss(avg_per_patient, 1)))
        patient_birth = date.fromisoformat(patient["date_of_birth"])
        min_diag_date = max(patient_birth + timedelta(days=365), date(2015, 1, 1))
        
        for _ in range(num_diagnoses):
            icd_code, description = random.choice(ICD_CODES)
            diag_date = fake.date_between(start_date=min_diag_date, end_date="today")
            
            diagnosis = {
                "id": str(uuid.uuid4()),
                "patient_id": patient["id"],
                "icd_code": icd_code,
                "description": description,
                "diagnosis_date": diag_date.isoformat(),
                "severity": random.choice(SEVERITIES),
            }
            diagnoses.append(diagnosis)
    
    return diagnoses


def generate_treatments(patients: list[dict], diagnoses: list[dict], avg_per_patient: float = 2.0) -> list[dict]:
    """Generate synthetic treatment records."""
    treatments = []
    patient_diagnoses = {}
    for diag in diagnoses:
        patient_diagnoses.setdefault(diag["patient_id"], []).append(diag)
    
    for patient in patients:
        patient_diags = patient_diagnoses.get(patient["id"], [])
        num_treatments = max(1, int(random.gauss(avg_per_patient, 1)))
        
        for _ in range(num_treatments):
            treatment_type = random.choice(TREATMENT_TYPES)
            related_diag = random.choice(patient_diags) if patient_diags else None
            
            if related_diag:
                start_date = date.fromisoformat(related_diag["diagnosis_date"]) + timedelta(days=random.randint(0, 14))
            else:
                start_date = fake.date_between(start_date="-3y", end_date="today")
            
            end_date = None
            if random.random() > 0.3:  # 70% chance treatment has ended
                end_date = start_date + timedelta(days=random.randint(7, 180))
                if end_date > date.today():
                    end_date = None
            
            treatment = {
                "id": str(uuid.uuid4()),
                "patient_id": patient["id"],
                "diagnosis_id": related_diag["id"] if related_diag else None,
                "treatment_type": treatment_type,
                "medication": random.choice(MEDICATIONS) if treatment_type == "Medication" else None,
                "dosage": f"{random.choice([1,2,3])}x daily" if treatment_type == "Medication" else None,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat() if end_date else None,
                "notes": fake.sentence() if random.random() > 0.7 else None,
            }
            treatments.append(treatment)
    
    return treatments


def generate_outcomes(patients: list[dict], treatments: list[dict], prob_per_treatment: float = 0.8) -> list[dict]:
    """Generate synthetic outcome records."""
    outcomes = []
    patient_treatments = {}
    for treat in treatments:
        patient_treatments.setdefault(treat["patient_id"], []).append(treat)
    
    for patient in patients:
        patient_treats = patient_treatments.get(patient["id"], [])
        
        for treat in patient_treats:
            if random.random() > prob_per_treatment:
                continue
            
            treat_start = date.fromisoformat(treat["start_date"])
            outcome_date = treat_start + timedelta(days=random.randint(14, 90))
            if outcome_date > date.today():
                outcome_date = date.today()
            
            outcome = {
                "id": str(uuid.uuid4()),
                "patient_id": patient["id"],
                "treatment_id": treat["id"],
                "outcome_type": random.choice(OUTCOME_TYPES),
                "status": random.choices(
                    OUTCOME_STATUSES,
                    weights=[40, 30, 10, 20]  # Bias toward positive outcomes
                )[0],
                "outcome_date": outcome_date.isoformat(),
                "notes": fake.sentence() if random.random() > 0.6 else None,
            }
            outcomes.append(outcome)
    
    return outcomes


def save_to_json(data: list[dict], filepath: Path):
    """Save data to JSON file."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Saved {len(data)} records to {filepath}")


def save_to_csv(data: list[dict], filepath: Path):
    """Save data to CSV file."""
    if not data:
        return
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} records to {filepath}")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic clinical data")
    parser.add_argument("--patients", type=int, default=10000, help="Number of patients to generate")
    parser.add_argument("--output-dir", type=str, default="data", help="Output directory")
    args = parser.parse_args()
    
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)
    
    print(f"Generating {args.patients} patients...")
    patients = generate_patients(args.patients)
    
    print("Generating diagnoses...")
    diagnoses = generate_diagnoses(patients)
    
    print("Generating treatments...")
    treatments = generate_treatments(patients, diagnoses)
    
    print("Generating outcomes...")
    outcomes = generate_outcomes(patients, treatments)
    
    # Save as JSON
    save_to_json(patients, output_dir / "patients.json")
    save_to_json(diagnoses, output_dir / "diagnoses.json")
    save_to_json(treatments, output_dir / "treatments.json")
    save_to_json(outcomes, output_dir / "outcomes.json")
    
    # Save as CSV
    save_to_csv(patients, output_dir / "patients.csv")
    save_to_csv(diagnoses, output_dir / "diagnoses.csv")
    save_to_csv(treatments, output_dir / "treatments.csv")
    save_to_csv(outcomes, output_dir / "outcomes.csv")
    
    print(f"\nSummary:")
    print(f"  Patients: {len(patients)}")
    print(f"  Diagnoses: {len(diagnoses)}")
    print(f"  Treatments: {len(treatments)}")
    print(f"  Outcomes: {len(outcomes)}")
    print(f"\nFiles saved to: {output_dir.absolute()}")


if __name__ == "__main__":
    main()
