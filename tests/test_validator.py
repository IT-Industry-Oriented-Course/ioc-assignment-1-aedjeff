"""Tests for parameter validation."""

import pytest
from datetime import datetime, timedelta
from validators.validator import FunctionValidator, ValidationError


class TestFunctionValidator:
    """Test suite for FunctionValidator."""
    
    def test_validate_patient_id_valid(self):
        """Test valid patient ID."""
        FunctionValidator.validate_patient_id("12345678")
        # Should not raise
    
    def test_validate_patient_id_invalid_length(self):
        """Test patient ID with wrong length."""
        with pytest.raises(ValidationError, match="must be 8 digits"):
            FunctionValidator.validate_patient_id("123")
        
        with pytest.raises(ValidationError, match="must be 8 digits"):
            FunctionValidator.validate_patient_id("123456789")
    
    def test_validate_patient_id_invalid_type(self):
        """Test patient ID with wrong type."""
        with pytest.raises(ValidationError, match="must be a string"):
            FunctionValidator.validate_patient_id(12345678)
    
    def test_validate_patient_id_non_numeric(self):
        """Test patient ID with non-numeric characters."""
        with pytest.raises(ValidationError, match="must be 8 digits"):
            FunctionValidator.validate_patient_id("1234567a")
    
    def test_validate_date_valid(self):
        """Test valid date."""
        dt = FunctionValidator.validate_date("2025-12-25")
        assert isinstance(dt, datetime)
    
    def test_validate_date_invalid_format(self):
        """Test invalid date format."""
        with pytest.raises(ValidationError, match="must be in ISO format"):
            FunctionValidator.validate_date("25-12-2025")
    
    def test_validate_future_datetime_valid(self):
        """Test future datetime."""
        future = (datetime.now() + timedelta(days=1)).isoformat()
        dt = FunctionValidator.validate_future_datetime(future)
        assert isinstance(dt, datetime)
    
    def test_validate_future_datetime_past(self):
        """Test past datetime raises error."""
        past = (datetime.now() - timedelta(days=1)).isoformat()
        with pytest.raises(ValidationError, match="must be in the future"):
            FunctionValidator.validate_future_datetime(past)
    
    def test_validate_enum_valid(self):
        """Test valid enum value."""
        FunctionValidator.validate_enum("cardiology", ["cardiology", "neurology"], "specialty")
        # Should not raise
    
    def test_validate_enum_invalid(self):
        """Test invalid enum value."""
        with pytest.raises(ValidationError, match="must be one of"):
            FunctionValidator.validate_enum("invalid", ["cardiology"], "specialty")
    
    def test_validate_search_patient_valid(self):
        """Test valid search_patient parameters."""
        params = {"name": "John Smith"}
        FunctionValidator.validate_search_patient(params)
    
    def test_validate_search_patient_missing_name(self):
        """Test search_patient without name."""
        with pytest.raises(ValidationError, match="Required field 'name'"):
            FunctionValidator.validate_search_patient({})
    
    def test_validate_search_patient_empty_name(self):
        """Test search_patient with empty name."""
        with pytest.raises(ValidationError, match="must be a non-empty string"):
            FunctionValidator.validate_search_patient({"name": ""})
    
    def test_validate_get_patient_info_valid(self):
        """Test valid get_patient_info parameters."""
        params = {"patient_id": "12345678"}
        FunctionValidator.validate_get_patient_info(params)
    
    def test_validate_get_patient_info_invalid_id(self):
        """Test get_patient_info with invalid ID."""
        with pytest.raises(ValidationError, match="must be 8 digits"):
            FunctionValidator.validate_get_patient_info({"patient_id": "123"})
    
    def test_validate_get_lab_results_valid(self):
        """Test valid get_lab_results parameters."""
        params = {"patient_id": "12345678", "test_type": "CBC"}
        FunctionValidator.validate_get_lab_results(params)
    
    def test_validate_get_lab_results_invalid_test_type(self):
        """Test get_lab_results with invalid test type."""
        params = {"patient_id": "12345678", "test_type": "invalid"}
        with pytest.raises(ValidationError, match="must be one of"):
            FunctionValidator.validate_get_lab_results(params)
    
    def test_validate_schedule_appointment_valid(self):
        """Test valid schedule_appointment parameters."""
        future = (datetime.now() + timedelta(days=1)).isoformat()
        params = {
            "patient_id": "12345678",
            "specialty": "cardiology",
            "date_time": future,
            "dry_run": True
        }
        FunctionValidator.validate_schedule_appointment(params)
    
    def test_validate_check_insurance_valid(self):
        """Test valid check_insurance parameters."""
        params = {"patient_id": "12345678", "service_type": "office_visit"}
        FunctionValidator.validate_check_insurance(params)
    
    def test_validate_unknown_function(self):
        """Test validation of unknown function."""
        with pytest.raises(ValidationError, match="Unknown function"):
            FunctionValidator.validate("unknown_function", {})