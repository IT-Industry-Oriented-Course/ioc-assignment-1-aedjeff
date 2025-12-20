"""Tests for function registry."""

import pytest
from functions.registry import FunctionRegistry


class TestFunctionRegistry:
    """Test suite for FunctionRegistry."""
    
    def test_get_all_functions(self):
        """Test getting all functions."""
        functions = FunctionRegistry.get_all_functions()
        assert len(functions) == 5
        assert all(isinstance(f, dict) for f in functions)
    
    def test_list_function_names(self):
        """Test listing function names."""
        names = FunctionRegistry.list_function_names()
        assert len(names) == 5
        assert "search_patient" in names
        assert "get_patient_info" in names
        assert "get_lab_results" in names
        assert "schedule_appointment" in names
        assert "check_insurance" in names
    
    def test_function_exists(self):
        """Test function existence check."""
        assert FunctionRegistry.function_exists("search_patient")
        assert FunctionRegistry.function_exists("get_patient_info")
        assert not FunctionRegistry.function_exists("invalid_function")
    
    def test_get_function_by_name(self):
        """Test getting function by name."""
        func = FunctionRegistry.get_function_by_name("search_patient")
        assert func["name"] == "search_patient"
        assert "description" in func
        assert "parameters" in func
        assert "required" in func["parameters"]
    
    def test_get_function_by_name_invalid(self):
        """Test getting invalid function raises error."""
        with pytest.raises(KeyError):
            FunctionRegistry.get_function_by_name("invalid_function")
    
    def test_function_schema_structure(self):
        """Test that all functions have proper schema structure."""
        for func in FunctionRegistry.get_all_functions():
            assert "name" in func
            assert "description" in func
            assert "parameters" in func
            assert "type" in func["parameters"]
            assert "properties" in func["parameters"]
            assert "required" in func["parameters"]
    
    def test_search_patient_schema(self):
        """Test search_patient function schema."""
        func = FunctionRegistry.get_function_by_name("search_patient")
        params = func["parameters"]["properties"]
        assert "name" in params
        assert "name" in func["parameters"]["required"]
        assert "dob" in params
    
    def test_get_patient_info_schema(self):
        """Test get_patient_info function schema."""
        func = FunctionRegistry.get_function_by_name("get_patient_info")
        params = func["parameters"]["properties"]
        assert "patient_id" in params
        assert "patient_id" in func["parameters"]["required"]
    
    def test_schedule_appointment_schema(self):
        """Test schedule_appointment function schema."""
        func = FunctionRegistry.get_function_by_name("schedule_appointment")
        params = func["parameters"]["properties"]
        assert "patient_id" in params
        assert "specialty" in params
        assert "date_time" in params
        assert "dry_run" in params
        assert "patient_id" in func["parameters"]["required"]
        assert "specialty" in func["parameters"]["required"]
        assert "date_time" in func["parameters"]["required"]
    
    def test_get_function_descriptions(self):
        """Test function descriptions formatting."""
        descriptions = FunctionRegistry.get_function_descriptions()
        assert isinstance(descriptions, str)
        assert "search_patient" in descriptions
        assert "get_patient_info" in descriptions
        assert len(descriptions.split('\n')) == 5