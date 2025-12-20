"""Function registry with schema definitions for LangChain."""

from typing import Dict, List, Any
from config import VALID_SPECIALTIES, VALID_TEST_TYPES, VALID_SERVICE_TYPES


class FunctionRegistry:
    """Registry of available healthcare functions with their schemas."""
    
    # Define functions in LangChain-compatible format
    FUNCTIONS: List[Dict[str, Any]] = [
        {
            "name": "search_patient",
            "description": "Search for patient records by name and optional date of birth. Returns a list of matching patients with their IDs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Patient's full or partial name to search for"
                    },
                    "dob": {
                        "type": "string",
                        "description": "Optional date of birth in ISO format (YYYY-MM-DD) to narrow search"
                    }
                },
                "required": ["name"]
            }
        },
        {
            "name": "get_patient_info",
            "description": "Retrieve detailed information for a specific patient including demographics, allergies, and current medications. Requires an 8-digit patient ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {
                        "type": "string",
                        "description": "8-digit patient identifier (must be exactly 8 digits)"
                    }
                },
                "required": ["patient_id"]
            }
        },
        {
            "name": "get_lab_results",
            "description": "Fetch laboratory test results for a patient. Can filter by test type (CBC, CMP, lipid_panel) or return all available results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {
                        "type": "string",
                        "description": "8-digit patient identifier"
                    },
                    "test_type": {
                        "type": "string",
                        "description": f"Optional test type filter. Must be one of: {', '.join(VALID_TEST_TYPES)}",
                        "enum": VALID_TEST_TYPES
                    }
                },
                "required": ["patient_id"]
            }
        },
        {
            "name": "find_available_slots",
            "description": "Find available appointment time slots for a given specialty within a date range. Returns a list of open slots with times and providers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "specialty": {
                        "type": "string",
                        "description": f"Medical specialty to search for. Must be one of: {', '.join(VALID_SPECIALTIES)}",
                        "enum": VALID_SPECIALTIES
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date for slot search in ISO format (YYYY-MM-DD)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date for slot search in ISO format (YYYY-MM-DD)"
                    },
                    "duration_minutes": {
                        "type": "integer",
                        "description": "Desired appointment duration in minutes. Default is 30 minutes.",
                        "default": 30
                    }
                },
                "required": ["specialty", "start_date", "end_date"]
            }
        },
        {
            "name": "schedule_appointment",
            "description": "Schedule a medical appointment for a patient with a specific specialty. Defaults to dry-run mode for safety (dry_run=true means it won't actually schedule).",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {
                        "type": "string",
                        "description": "8-digit patient identifier"
                    },
                    "specialty": {
                        "type": "string",
                        "description": f"Medical specialty. Must be one of: {', '.join(VALID_SPECIALTIES)}",
                        "enum": VALID_SPECIALTIES
                    },
                    "date_time": {
                        "type": "string",
                        "description": "Appointment date and time in ISO format (YYYY-MM-DD HH:MM). Must be in the future."
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "If true, only simulate without actually scheduling. Default is true.",
                        "default": True
                    }
                },
                "required": ["patient_id", "specialty", "date_time"]
            }
        },
        {
            "name": "check_insurance",
            "description": "Verify insurance coverage and copay amount for a specific service type.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {
                        "type": "string",
                        "description": "8-digit patient identifier"
                    },
                    "service_type": {
                        "type": "string",
                        "description": f"Type of medical service. Must be one of: {', '.join(VALID_SERVICE_TYPES)}",
                        "enum": VALID_SERVICE_TYPES
                    }
                },
                "required": ["patient_id", "service_type"]
            }
        }
    ]
    
    @classmethod
    def get_function_by_name(cls, name: str) -> Dict[str, Any]:
        """Get function definition by name."""
        for func in cls.FUNCTIONS:
            if func["name"] == name:
                return func
        raise KeyError(f"Function '{name}' not found in registry")
    
    @classmethod
    def get_all_functions(cls) -> List[Dict[str, Any]]:
        """Get all function definitions."""
        return cls.FUNCTIONS
    
    @classmethod
    def list_function_names(cls) -> List[str]:
        """Get list of all function names."""
        return [func["name"] for func in cls.FUNCTIONS]
    
    @classmethod
    def function_exists(cls, name: str) -> bool:
        """Check if function exists."""
        return name in cls.list_function_names()
    
    @classmethod
    def get_function_descriptions(cls) -> str:
        """Get formatted string of all function descriptions."""
        descriptions = []
        for func in cls.FUNCTIONS:
            params = ", ".join(func["parameters"]["required"])
            descriptions.append(f"- {func['name']}({params}): {func['description']}")
        return "\n".join(descriptions)