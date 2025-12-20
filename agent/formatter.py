"""Response formatter for natural language output."""

from typing import Any, List, Dict
from datetime import datetime


class ResponseFormatter:
    """Formats function results into natural language responses."""
    
    @staticmethod
    def format(function_name: str, result: Any, dry_run: bool = False) -> str:
        """
        Format function result into natural language.
        
        Args:
            function_name: Name of function that was called
            result: Raw function result
            dry_run: Whether this was a dry run
            
        Returns:
            Formatted natural language response
        """
        if function_name == "search_patient":
            return ResponseFormatter._format_search_patient(result)
        elif function_name == "get_patient_info":
            return ResponseFormatter._format_patient_info(result)
        elif function_name == "get_lab_results":
            return ResponseFormatter._format_lab_results(result)
        elif function_name == "find_available_slots":
            return ResponseFormatter._format_available_slots(result)
        elif function_name == "schedule_appointment":
            return ResponseFormatter._format_appointment(result, dry_run)
        elif function_name == "check_insurance":
            return ResponseFormatter._format_insurance(result)
        else:
            return str(result)
    
    @staticmethod
    def _format_search_patient(result: List[Dict[str, Any]]) -> str:
        """Format patient search results."""
        if not result:
            return "No patients found matching that criteria."
        
        if len(result) == 1:
            p = result[0]
            return f"Found patient: {p['name']} (MRN: {p['patient_id']}, DOB: {p['dob']})"
        
        output = f"Found {len(result)} patients:\n"
        for i, p in enumerate(result, 1):
            output += f"  {i}. {p['name']} (MRN: {p['patient_id']}, DOB: {p['dob']})\n"
        output += "\nPlease specify which patient by providing their MRN."
        return output
    
    @staticmethod
    def _format_patient_info(result: Dict[str, Any]) -> str:
        """Format patient information."""
        allergies = ', '.join(result['allergies']) if result['allergies'] else 'None'
        medications = ', '.join(result['medications']) if result['medications'] else 'None'
        
        return f"""Patient Information:
─────────────────────
Name: {result['name']}
MRN: {result['patient_id']}
Date of Birth: {result['dob']}

Allergies: {allergies}
Current Medications: {medications}"""
    
    @staticmethod
    def _format_lab_results(result: List[Dict[str, Any]]) -> str:
        """Format laboratory results."""
        if not result:
            return "No laboratory results found for this patient."
        
        # Group by test type
        by_type: Dict[str, List[Dict[str, Any]]] = {}
        for test in result:
            test_type = test.get('test_type', 'Unknown')
            if test_type not in by_type:
                by_type[test_type] = []
            by_type[test_type].append(test)
        
        output = "Laboratory Results:\n─────────────────────\n"
        
        for test_type, tests in by_type.items():
            test_date = tests[0].get('date', 'Unknown date')
            output += f"\n{test_type} ({test_date}):\n"
            
            for test in tests:
                name = test['test_name']
                value = test['value']
                unit = test['unit']
                normal = test['normal_range']
                
                # Simple flag for out of range (very basic)
                flag = ""
                output += f"  • {name}: {value} {unit} (Normal: {normal}){flag}\n"
        
        output += "\n⚠️  Please consult with your physician to interpret these results."
        return output
    
    @staticmethod
    def _format_available_slots(result: List[Dict[str, Any]]) -> str:
        """Format available appointment slots."""
        if not result:
            return "No available appointment slots found for the requested criteria."
        
        output = f"Available Appointment Slots:\n─────────────────────\n"
        output += f"Found {len(result)} available slot{'s' if len(result) != 1 else ''}:\n\n"
        
        for i, slot in enumerate(result, 1):
            slot_id = slot.get('slot_id', 'N/A')
            start_time = slot.get('start_time', 'Unknown')
            duration = slot.get('duration', 30)
            provider = slot.get('provider', 'Available Provider')
            specialty = slot.get('specialty', 'Unknown')
            
            output += f"{i}. {start_time} ({duration} min)\n"
            output += f"   Provider: {provider}\n"
            output += f"   Specialty: {specialty}\n"
            output += f"   Slot ID: {slot_id}\n\n"
        
        output += "💡 To schedule an appointment, use: schedule_appointment with patient ID and desired time."
        return output
    
    @staticmethod
    def _format_appointment(result: Dict[str, Any], dry_run: bool) -> str:
        """Format appointment scheduling result."""
        patient = result.get('patient_name', 'Patient')
        specialty = result.get('specialty', 'Unknown').title()
        date_time = result.get('date_time', 'Unknown')
        confirmation = result.get('confirmation_number', 'N/A')
        
        if dry_run or result.get('dry_run'):
            return f"""Appointment Preview (DRY RUN):
─────────────────────────────
Patient: {patient}
Specialty: {specialty}
Date/Time: {date_time}
Confirmation #: {confirmation}

Status: Ready to schedule
⚠️  This is a preview. Reply 'confirm' to actually schedule this appointment."""
        else:
            return f"""✓ Appointment Confirmed!
─────────────────────────────
Patient: {patient}
Specialty: {specialty}
Date/Time: {date_time}
Confirmation #: {confirmation}

Status: CONFIRMED"""
    
    @staticmethod
    def _format_insurance(result: Dict[str, Any]) -> str:
        """Format insurance coverage information."""
        covered = result.get('covered', False)
        plan = result.get('plan_name', 'N/A')
        copay = result.get('copay_amount', 0)
        notes = result.get('notes', '')
        
        if covered:
            return f"""✓ Insurance Coverage Verified
─────────────────────────────
Status: COVERED
Plan: {plan}
Copay: ${copay}
Notes: {notes}"""
        else:
            return f"""✗ Insurance Coverage Check
─────────────────────────────
Status: NOT COVERED
Notes: {notes}

Please contact your insurance provider for more information."""
    
    @staticmethod
    def format_workflow_step(step_num: int, total_steps: int, description: str) -> str:
        """Format workflow step progress."""
        return f"[Step {step_num}/{total_steps}] {description}..."
    
    @staticmethod
    def format_error(error: Exception) -> str:
        """Format error message for user."""
        error_str = str(error)
        
        # Provide helpful context for common errors
        if "unavailable" in error_str.lower():
            return f"⚠️  {error_str}\nPlease try again in a moment."
        elif "not found" in error_str.lower():
            return f"⚠️  {error_str}"
        else:
            return f"⚠️  An error occurred: {error_str}"