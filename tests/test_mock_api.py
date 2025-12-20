"""Tests for mock API."""

import pytest
from utils.mock_api import MockAPI


class TestMockAPI:
    """Test suite for MockAPI."""
    
    @pytest.fixture
    def api(self):
        """Create MockAPI instance."""
        return MockAPI()
    
    def test_search_patient_returns_results(self, api):
        """Test search_patient returns results."""
        results = api.search_patient("John")
        assert isinstance(results, list)
        assert len(results) > 0
        assert all("patient_id" in r for r in results)
        assert all("name" in r for r in results)
    
    def test_search_patient_with_dob(self, api):
        """Test search_patient with DOB filter."""
        results = api.search_patient("John", "1990-01-01")
        assert isinstance(results, list)
    
    def test_get_patient_info_returns_data(self, api):
        """Test get_patient_info returns patient data."""
        result = api.get_patient_info("12345678")
        assert result["patient_id"] == "12345678"
        assert "name" in result
        assert "dob" in result
        assert "allergies" in result
        assert "medications" in result
    
    def test_get_patient_info_consistency(self, api):
        """Test get_patient_info returns consistent data."""
        result1 = api.get_patient_info("12345678")
        result2 = api.get_patient_info("12345678")
        assert result1["name"] == result2["name"]
        assert result1["dob"] == result2["dob"]
    
    def test_get_lab_results_returns_data(self, api):
        """Test get_lab_results returns lab data."""
        results = api.get_lab_results("12345678")
        assert isinstance(results, list)
        assert len(results) > 0
        assert all("test_name" in r for r in results)
        assert all("value" in r for r in results)
        assert all("normal_range" in r for r in results)
    
    def test_get_lab_results_with_filter(self, api):
        """Test get_lab_results with test_type filter."""
        results = api.get_lab_results("12345678", "CBC")
        assert isinstance(results, list)
        assert all(r["test_type"] == "CBC" for r in results)
    
    def test_schedule_appointment_dry_run(self, api):
        """Test schedule_appointment in dry-run mode."""
        result = api.schedule_appointment(
            "12345678",
            "cardiology",
            "2025-12-25 14:00",
            dry_run=True
        )
        assert result["status"] == "DRY_RUN"
        assert result["dry_run"] is True
        assert "appointment_id" in result
        assert "confirmation_number" in result
    
    def test_schedule_appointment_confirmed(self, api):
        """Test schedule_appointment in confirmed mode."""
        result = api.schedule_appointment(
            "12345678",
            "cardiology",
            "2025-12-25 14:00",
            dry_run=False
        )
        assert result["status"] == "CONFIRMED"
        assert result["dry_run"] is False
    
    def test_check_insurance_returns_data(self, api):
        """Test check_insurance returns coverage data."""
        result = api.check_insurance("12345678", "office_visit")
        assert "covered" in result
        assert "copay_amount" in result
        assert "plan_name" in result
        assert "notes" in result
    
    def test_check_insurance_copay_logic(self, api):
        """Test check_insurance copay logic."""
        result = api.check_insurance("12345678", "office_visit")
        if result["covered"]:
            assert result["copay_amount"] > 0
        else:
            assert result["copay_amount"] == 0