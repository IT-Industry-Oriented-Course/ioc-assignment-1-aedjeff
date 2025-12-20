"""Mock API implementations for testing."""

import time
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from faker import Faker

fake = Faker()
Faker.seed(12345)  # For consistent results


class MockAPI:
    """Mock healthcare API with realistic fake data."""
    
    def __init__(self):
        """Initialize mock API with consistent patient data."""
        self._patient_cache: Dict[str, Dict[str, Any]] = {}
        self._generate_sample_patients()
    
    def _generate_sample_patients(self) -> None:
        """Generate a few consistent sample patients."""
        sample_ids = ["12345678", "23456789", "34567890", "45678901", "56789012"]
        
        for patient_id in sample_ids:
            self._patient_cache[patient_id] = {
                "patient_id": patient_id,
                "name": fake.name(),
                "dob": fake.date_of_birth(minimum_age=18, maximum_age=85).isoformat(),
                "allergies": random.sample(
                    ["Penicillin", "Peanuts", "Latex", "Aspirin", "None"],
                    k=random.randint(0, 2)
                ),
                "medications": random.sample(
                    ["Lisinopril 10mg", "Metformin 500mg", "Atorvastatin 20mg", 
                     "Levothyroxine 50mcg", "None"],
                    k=random.randint(0, 3)
                )
            }
    
    def _simulate_delay(self) -> None:
        """Simulate API latency (100-300ms)."""
        time.sleep(random.uniform(0.1, 0.3))
    
    def _simulate_failure(self) -> bool:
        """Randomly simulate API failures (10% chance)."""
        return random.random() < 0.1
    
    def _get_or_create_patient(self, patient_id: str) -> Dict[str, Any]:
        """Get existing patient or create new one."""
        if patient_id not in self._patient_cache:
            self._patient_cache[patient_id] = {
                "patient_id": patient_id,
                "name": fake.name(),
                "dob": fake.date_of_birth(minimum_age=18, maximum_age=85).isoformat(),
                "allergies": random.sample(
                    ["Penicillin", "Peanuts", "Latex", "Aspirin"],
                    k=random.randint(0, 2)
                ) or ["None"],
                "medications": random.sample(
                    ["Lisinopril 10mg", "Metformin 500mg", "Atorvastatin 20mg"],
                    k=random.randint(0, 2)
                ) or ["None"]
            }
        return self._patient_cache[patient_id]
    
    def search_patient(self, name: str, dob: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for patients by name and optional DOB."""
        self._simulate_delay()
        
        if self._simulate_failure():
            raise Exception("Patient database temporarily unavailable")
        
        results = []
        for patient in self._patient_cache.values():
            if name.lower() in patient["name"].lower():
                if dob is None or patient["dob"] == dob:
                    results.append({
                        "patient_id": patient["patient_id"],
                        "name": patient["name"],
                        "dob": patient["dob"]
                    })
        
        # If no results, generate a random match
        if not results:
            patient_id = f"{random.randint(10000000, 99999999)}"
            results.append({
                "patient_id": patient_id,
                "name": name,
                "dob": dob or fake.date_of_birth(minimum_age=18, maximum_age=85).isoformat()
            })
        
        return results[:5]
    
    def get_patient_info(self, patient_id: str) -> Dict[str, Any]:
        """Get detailed patient information."""
        self._simulate_delay()
        
        if self._simulate_failure():
            raise Exception("Electronic Health Records system unavailable")
        
        return self._get_or_create_patient(patient_id)
    
    def get_lab_results(
        self, 
        patient_id: str, 
        test_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get laboratory results for a patient."""
        self._simulate_delay()
        
        if self._simulate_failure():
            raise Exception("Laboratory information system unavailable")
        
        self._get_or_create_patient(patient_id)
        
        test_definitions = {
            "CBC": [
                ("WBC", random.uniform(4.5, 11.0), "4.5-11.0", "K/uL"),
                ("RBC", random.uniform(4.5, 5.5), "4.5-5.5", "M/uL"),
                ("Hemoglobin", random.uniform(13.5, 17.5), "13.5-17.5", "g/dL"),
                ("Hematocrit", random.uniform(38, 50), "38-50", "%"),
                ("Platelets", random.uniform(150, 400), "150-400", "K/uL"),
            ],
            "CMP": [
                ("Glucose", random.uniform(70, 100), "70-100", "mg/dL"),
                ("Calcium", random.uniform(8.5, 10.5), "8.5-10.5", "mg/dL"),
                ("Sodium", random.uniform(136, 145), "136-145", "mmol/L"),
                ("Potassium", random.uniform(3.5, 5.0), "3.5-5.0", "mmol/L"),
                ("Creatinine", random.uniform(0.7, 1.3), "0.7-1.3", "mg/dL"),
            ],
            "lipid_panel": [
                ("Total Cholesterol", random.uniform(125, 200), "<200", "mg/dL"),
                ("LDL", random.uniform(50, 130), "<100", "mg/dL"),
                ("HDL", random.uniform(40, 80), ">40", "mg/dL"),
                ("Triglycerides", random.uniform(50, 150), "<150", "mg/dL"),
            ]
        }
        
        results = []
        test_date = (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat()
        
        if test_type:
            tests = {test_type: test_definitions[test_type]}
        else:
            tests = test_definitions
        
        for test_name, test_values in tests.items():
            for name, value, normal_range, unit in test_values:
                results.append({
                    "test_name": name,
                    "test_type": test_name,
                    "value": round(value, 1),
                    "unit": unit,
                    "normal_range": normal_range,
                    "date": test_date
                })
        
        return results
    
    def find_available_slots(
        self,
        specialty: str,
        start_date: str,
        end_date: str,
        duration_minutes: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Find available appointment slots for a specialty.
        
        Args:
            specialty: Medical specialty
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            duration_minutes: Appointment duration in minutes
        
        Returns:
            List of available time slots
        """
        self._simulate_delay()
        
        if self._simulate_failure():
            raise Exception("Appointment scheduling system unavailable")
        
        slots = []
        current = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        
        slot_counter = random.randint(1000, 9999)
        
        while current < end and len(slots) < 10:
            # Only generate slots for weekdays
            if current.weekday() < 5:  # Monday = 0, Friday = 4
                # Standard clinic hours: 9 AM - 5 PM
                available_hours = [9, 10, 11, 14, 15, 16]
                
                for hour in available_hours:
                    if len(slots) >= 10:
                        break
                    
                    # 70% chance slot is available
                    if random.random() > 0.3:
                        slot_time = current.replace(
                            hour=hour,
                            minute=0,
                            second=0,
                            microsecond=0
                        )
                        
                        # Skip past times
                        if slot_time < datetime.now():
                            continue
                        
                        # Generate provider name based on specialty
                        provider_titles = {
                            'cardiology': 'Cardiologist',
                            'dermatology': 'Dermatologist',
                            'endocrinology': 'Endocrinologist',
                            'gastroenterology': 'Gastroenterologist',
                            'neurology': 'Neurologist',
                            'oncology': 'Oncologist',
                            'orthopedics': 'Orthopedic Surgeon',
                            'pediatrics': 'Pediatrician',
                            'psychiatry': 'Psychiatrist',
                            'radiology': 'Radiologist'
                        }
                        
                        provider_title = provider_titles.get(specialty, 'Specialist')
                        
                        slots.append({
                            'slot_id': f'SLOT-{slot_counter}',
                            'start_time': slot_time.strftime('%Y-%m-%d %H:%M'),
                            'duration': duration_minutes,
                            'specialty': specialty.title(),
                            'status': 'available',
                            'provider': f'Dr. {fake.last_name()}, {provider_title}'
                        })
                        
                        slot_counter += 1
            
            current += timedelta(days=1)
        
        if not slots:
            # Ensure at least one slot is returned
            next_weekday = datetime.now() + timedelta(days=1)
            while next_weekday.weekday() >= 5:
                next_weekday += timedelta(days=1)
            
            next_weekday = next_weekday.replace(hour=10, minute=0, second=0, microsecond=0)
            
            slots.append({
                'slot_id': f'SLOT-{slot_counter}',
                'start_time': next_weekday.strftime('%Y-%m-%d %H:%M'),
                'duration': duration_minutes,
                'specialty': specialty.title(),
                'status': 'available',
                'provider': f'Dr. {fake.last_name()}, {specialty.title()} Specialist'
            })
        
        return slots
    
    def schedule_appointment(
        self, 
        patient_id: str, 
        specialty: str, 
        date_time: str,
        dry_run: bool = True
    ) -> Dict[str, Any]:
        """Schedule an appointment."""
        self._simulate_delay()
        
        if self._simulate_failure():
            raise Exception("Appointment scheduling system unavailable")
        
        patient = self._get_or_create_patient(patient_id)
        appointment_id = f"APT-{random.randint(10000, 99999)}"
        
        return {
            "appointment_id": appointment_id,
            "confirmation_number": appointment_id,
            "patient_name": patient["name"],
            "specialty": specialty,
            "date_time": date_time,
            "status": "DRY_RUN" if dry_run else "CONFIRMED",
            "dry_run": dry_run
        }
    
    def check_insurance(
        self, 
        patient_id: str, 
        service_type: str
    ) -> Dict[str, Any]:
        """Check insurance coverage for a service."""
        self._simulate_delay()
        
        if self._simulate_failure():
            raise Exception("Insurance verification system unavailable")
        
        self._get_or_create_patient(patient_id)
        
        covered = random.random() < 0.85
        
        copay_amounts = {
            "office_visit": 25,
            "lab_work": 15,
            "imaging": 50,
            "surgery": 250,
            "emergency": 150,
            "specialist_consultation": 40
        }
        
        copay = copay_amounts.get(service_type, 30) if covered else 0
        
        return {
            "covered": covered,
            "copay_amount": copay,
            "plan_name": "Blue Shield PPO" if covered else "N/A",
            "notes": "Covered under current plan" if covered else "Service not covered"
        }