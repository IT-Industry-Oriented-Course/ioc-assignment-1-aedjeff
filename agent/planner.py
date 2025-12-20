"""Workflow planner for multi-step operations."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class WorkflowStep:
    """A single step in a workflow."""
    function: str
    parameters: Dict[str, Any]
    depends_on: Optional[int] = None  # Index of step this depends on
    parameter_mapping: Optional[Dict[str, str]] = None  # Map result fields to parameters
    description: str = ""


class WorkflowPlanner:
    """Plans and executes multi-step workflows."""
    
    def __init__(self):
        """Initialize workflow planner."""
        self.workflow_templates = {
            'schedule_with_search': self._plan_schedule_with_search,
            'full_appointment_workflow': self._plan_full_appointment_workflow,
        }
    
    def needs_multi_step(self, function: str, parameters: Dict[str, Any], user_message: str) -> bool:
        """
        Determine if request needs multi-step workflow.
        
        Args:
            function: Intended function
            parameters: Function parameters
            user_message: Original user message
            
        Returns:
            True if multi-step workflow needed
        """
        # Schedule appointment without patient ID needs search first
        if function == 'schedule_appointment' and not parameters.get('patient_id'):
            return True
        
        # Check if user mentioned insurance or coverage
        if function == 'schedule_appointment' and any(word in user_message.lower() for word in ['insurance', 'coverage', 'covered']):
            return True
        
        return False
    
    def plan_workflow(
        self,
        function: str,
        parameters: Dict[str, Any],
        user_message: str
    ) -> List[WorkflowStep]:
        """
        Plan a multi-step workflow.
        
        Args:
            function: Target function
            parameters: Initial parameters
            user_message: User's request
            
        Returns:
            List of workflow steps
        """
        # Schedule appointment without patient ID
        if function == 'schedule_appointment' and not parameters.get('patient_id'):
            if 'name' in parameters:
                return self._plan_schedule_with_search(parameters)
        
        # Schedule with insurance check
        if function == 'schedule_appointment' and any(word in user_message.lower() for word in ['insurance', 'coverage']):
            return self._plan_full_appointment_workflow(parameters)
        
        # Default: single step
        return [WorkflowStep(
            function=function,
            parameters=parameters,
            description=f"Execute {function}"
        )]
    
    def _plan_schedule_with_search(self, parameters: Dict[str, Any]) -> List[WorkflowStep]:
        """Plan workflow: search patient -> schedule appointment."""
        name = parameters.get('name', '')
        dob = parameters.get('dob')
        
        steps = [
            WorkflowStep(
                function='search_patient',
                parameters={'name': name, 'dob': dob} if dob else {'name': name},
                description=f"Search for patient: {name}"
            ),
            WorkflowStep(
                function='schedule_appointment',
                parameters={
                    'specialty': parameters.get('specialty'),
                    'date_time': parameters.get('date_time'),
                    'dry_run': parameters.get('dry_run', True)
                },
                depends_on=0,
                parameter_mapping={'patient_id': 'patient_id'},
                description="Schedule appointment"
            )
        ]
        
        return steps
    
    def _plan_full_appointment_workflow(self, parameters: Dict[str, Any]) -> List[WorkflowStep]:
        """Plan workflow: search -> insurance check -> schedule."""
        name = parameters.get('name', '')
        
        steps = [
            WorkflowStep(
                function='search_patient',
                parameters={'name': name},
                description=f"Search for patient: {name}"
            ),
            WorkflowStep(
                function='check_insurance',
                parameters={'service_type': 'specialist_consultation'},
                depends_on=0,
                parameter_mapping={'patient_id': 'patient_id'},
                description="Check insurance coverage"
            ),
            WorkflowStep(
                function='schedule_appointment',
                parameters={
                    'specialty': parameters.get('specialty'),
                    'date_time': parameters.get('date_time'),
                    'dry_run': parameters.get('dry_run', True)
                },
                depends_on=0,
                parameter_mapping={'patient_id': 'patient_id'},
                description="Schedule appointment"
            )
        ]
        
        return steps
    
    def resolve_dependencies(
        self,
        step: WorkflowStep,
        previous_results: List[Any]
    ) -> Dict[str, Any]:
        """
        Resolve parameter dependencies from previous step results.
        
        Args:
            step: Current workflow step
            previous_results: Results from previous steps
            
        Returns:
            Updated parameters with resolved dependencies
        """
        params = step.parameters.copy()
        
        if step.depends_on is not None and step.parameter_mapping:
            dependency_result = previous_results[step.depends_on]
            
            # Handle search_patient result (list)
            if isinstance(dependency_result, list) and len(dependency_result) > 0:
                dependency_result = dependency_result[0]  # Take first match
            
            # Map fields from dependency result to current parameters
            for result_field, param_name in step.parameter_mapping.items():
                if isinstance(dependency_result, dict) and result_field in dependency_result:
                    params[param_name] = dependency_result[result_field]
        
        return params
    
    def format_workflow_plan(self, steps: List[WorkflowStep]) -> str:
        """Format workflow plan for user display."""
        output = "Workflow Plan:\n"
        for i, step in enumerate(steps, 1):
            output += f"  {i}. {step.description}\n"
        return output