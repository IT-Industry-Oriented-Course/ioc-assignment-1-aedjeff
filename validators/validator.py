"""Input validation for healthcare agent functions."""

import re
from datetime import datetime
from typing import Dict, List, Any
from config import (
    PATIENT_ID_PATTERN,
    VALID_SPECIALTIES,
    VALID_TEST_TYPES,
    VALID_SERVICE_TYPES
)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class FunctionValidator:
    """Validates function parameters against defined schemas."""
    
    @staticmethod
    def validate_patient_id(patient_id: str) -> None:
        """Validate patient ID format (8 digits)."""
        if not isinstance(patient_id, str):
            raise ValidationError(f"Patient ID must be a string, got {type(patient_id).__name__}")
        
        # Allow FHIR IDs (alphanumeric) or standard 8-digit IDs
        if not (re.match(PATIENT_ID_PATTERN, patient_id) or re.match(r'^[A-Za-z0-9\-]+$', patient_id)):
            raise ValidationError(f"Patient ID must be 8 digits or valid FHIR ID, got: {patient_id}")
    
    @staticmethod
    def validate_date(date_str: str, field_name: str = "date") -> datetime:
        """Validate and parse date string in ISO format."""
        if not isinstance(date_str, str):
            raise ValidationError(f"{field_name} must be a string")
        
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except ValueError:
            raise ValidationError(
                f"{field_name} must be in ISO format (YYYY-MM-DD or YYYY-MM-DD HH:MM)"
            )
    
    @staticmethod
    def validate_future_datetime(date_str: str) -> datetime:
        """Validate that datetime is in the future."""
        dt = FunctionValidator.validate_date(date_str, "appointment date")
        
        if dt < datetime.now():
            raise ValidationError(f"Appointment date must be in the future, got: {date_str}")
        
        return dt
    
    @staticmethod
    def validate_date_range(start_date: str, end_date: str) -> None:
        """Validate date range (start must be before end)."""
        start_dt = FunctionValidator.validate_date(start_date, "start_date")
        end_dt = FunctionValidator.validate_date(end_date, "end_date")
        
        if start_dt > end_dt:
            raise ValidationError(f"start_date ({start_date}) must be before end_date ({end_date})")
        
        # Check that date range is reasonable (not more than 90 days)
        delta = end_dt - start_dt
        if delta.days > 90:
            raise ValidationError(f"Date range cannot exceed 90 days (got {delta.days} days)")
    
    @staticmethod
    def validate_enum(value: str, valid_values: List[str], field_name: str) -> None:
        """Validate that value is in allowed enum values."""
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} must be a string")
        
        if value not in valid_values:
            raise ValidationError(
                f"{field_name} must be one of {valid_values}, got: {value}"
            )
    
    @staticmethod
    def validate_required_field(params: Dict[str, Any], field: str) -> None:
        """Check that required field is present."""
        if field not in params or params[field] is None:
            raise ValidationError(f"Required field '{field}' is missing")
    
    @staticmethod
    def validate_search_patient(params: Dict[str, Any]) -> None:
        """Validate search_patient parameters."""
        FunctionValidator.validate_required_field(params, "name")
        
        if not isinstance(params["name"], str) or len(params["name"].strip()) == 0:
            raise ValidationError("Patient name must be a non-empty string")
        
        if "dob" in params and params["dob"] is not None:
            FunctionValidator.validate_date(params["dob"], "date of birth")
    
    @staticmethod
    def validate_get_patient_info(params: Dict[str, Any]) -> None:
        """Validate get_patient_info parameters."""
        FunctionValidator.validate_required_field(params, "patient_id")
        FunctionValidator.validate_patient_id(params["patient_id"])
    
    @staticmethod
    def validate_get_lab_results(params: Dict[str, Any]) -> None:
        """Validate get_lab_results parameters."""
        FunctionValidator.validate_required_field(params, "patient_id")
        FunctionValidator.validate_patient_id(params["patient_id"])
        
        if "test_type" in params and params["test_type"] is not None:
            FunctionValidator.validate_enum(
                params["test_type"],
                VALID_TEST_TYPES,
                "test_type"
            )
    
    @staticmethod
    def validate_find_available_slots(params: Dict[str, Any]) -> None:
        """Validate find_available_slots parameters."""
        FunctionValidator.validate_required_field(params, "specialty")
        FunctionValidator.validate_enum(
            params["specialty"],
            VALID_SPECIALTIES,
            "specialty"
        )
        
        FunctionValidator.validate_required_field(params, "start_date")
        FunctionValidator.validate_required_field(params, "end_date")
        
        # Validate date format and range
        FunctionValidator.validate_date_range(params["start_date"], params["end_date"])
        
        # Validate duration if provided
        if "duration_minutes" in params:
            duration = params["duration_minutes"]
            if not isinstance(duration, int):
                raise ValidationError("duration_minutes must be an integer")
            if duration < 15 or duration > 240:
                raise ValidationError(f"duration_minutes must be between 15 and 240, got: {duration}")
    
    @staticmethod
    def validate_schedule_appointment(params: Dict[str, Any]) -> None:
        """Validate schedule_appointment parameters."""
        FunctionValidator.validate_required_field(params, "patient_id")
        FunctionValidator.validate_patient_id(params["patient_id"])
        
        FunctionValidator.validate_required_field(params, "specialty")
        FunctionValidator.validate_enum(
            params["specialty"],
            VALID_SPECIALTIES,
            "specialty"
        )
        
        FunctionValidator.validate_required_field(params, "date_time")
        FunctionValidator.validate_future_datetime(params["date_time"])
        
        if "dry_run" in params and not isinstance(params.get("dry_run", True), bool):
            raise ValidationError("dry_run must be a boolean")
    
    @staticmethod
    def validate_check_insurance(params: Dict[str, Any]) -> None:
        """Validate check_insurance parameters."""
        FunctionValidator.validate_required_field(params, "patient_id")
        FunctionValidator.validate_patient_id(params["patient_id"])
        
        FunctionValidator.validate_required_field(params, "service_type")
        FunctionValidator.validate_enum(
            params["service_type"],
            VALID_SERVICE_TYPES,
            "service_type"
        )
    
    @staticmethod
    def validate(function_name: str, params: Dict[str, Any]) -> None:
        """Validate parameters for a given function."""
        validators = {
            "search_patient": FunctionValidator.validate_search_patient,
            "get_patient_info": FunctionValidator.validate_get_patient_info,
            "get_lab_results": FunctionValidator.validate_get_lab_results,
            "find_available_slots": FunctionValidator.validate_find_available_slots,
            "schedule_appointment": FunctionValidator.validate_schedule_appointment,
            "check_insurance": FunctionValidator.validate_check_insurance,
        }
        
        if function_name not in validators:
            raise ValidationError(f"Unknown function: {function_name}")
        
        validators[function_name](params)