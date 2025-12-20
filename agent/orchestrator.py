"""Enhanced LangChain-based healthcare agent orchestrator with multi-step workflows."""

import json
import re
import time
from typing import Any, Dict, List, Optional
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.prompts import ChatPromptTemplate

from config import HF_MODEL, HF_API_TOKEN, TEMPERATURE, MAX_TOKENS, USE_EXTERNAL_API
from functions.registry import FunctionRegistry
from validators.validator import FunctionValidator, ValidationError
from utils.mock_api import MockAPI
from utils.logger import get_logger
from agent.safety_filter import SafetyFilter
from agent.context import ConversationContext
from agent.planner import WorkflowPlanner, WorkflowStep
from agent.formatter import ResponseFormatter


class HealthcareAgent:
    """
    Enhanced LangChain-powered healthcare workflow coordinator.
    
    Features:
    - Multi-step workflow planning
    - Conversation context tracking
    - Safety filtering
    - Natural language responses
    - External FHIR API integration
    """
    
    SYSTEM_PROMPT = """You are a healthcare workflow assistant. You help clinicians and administrators by identifying which functions to call based on their requests.

IMPORTANT RULES:
- You do NOT provide medical advice, diagnoses, or treatment recommendations
- You ONLY coordinate workflows by calling functions
- If a patient name is mentioned but no ID, use search_patient first
- Always use dry_run=true for appointments unless explicitly confirmed
- Be concise and clear

AVAILABLE FUNCTIONS:
{function_descriptions}

RESPONSE FORMAT - You MUST respond with ONLY a JSON object:
{{
    "function": "function_name",
    "parameters": {{"param1": "value1", "param2": "value2"}},
    "reasoning": "why you chose this function"
}}

If multiple patients are mentioned, focus on the first one.
If the request is unclear, respond with:
{{
    "function": "none",
    "parameters": {{}},
    "reasoning": "request is unclear"
}}

Extract parameters carefully:
- For dates: use ISO format (YYYY-MM-DD HH:MM)
- For patient_id: must be 8 digits
- For specialty: use lowercase (cardiology, dermatology, etc.)
- For service_type: use snake_case (office_visit, lab_work, etc.)

Your response:"""
    
    def __init__(self):
        """Initialize the enhanced healthcare agent."""
        self.logger = get_logger()
        self.validator = FunctionValidator()
        self.safety_filter = SafetyFilter()
        self.context = ConversationContext(max_history=3)
        self.planner = WorkflowPlanner()
        self.formatter = ResponseFormatter()
        
        # Initialize API client (external or mock)
        self._initialize_api_client()
        
        # Initialize HuggingFace LLM
        try:
            base_llm = HuggingFaceEndpoint(
                repo_id=HF_MODEL,
                huggingfacehub_api_token=HF_API_TOKEN,
                temperature=TEMPERATURE,
                max_new_tokens=MAX_TOKENS,
            )
            self.llm = ChatHuggingFace(llm=base_llm)
            self.logger.logger.info(f"Initialized LLM: {HF_MODEL}")
        except Exception as e:
            self.logger.log_error(f"Failed to initialize HuggingFace model: {e}")
            raise
        
        # Create prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self.SYSTEM_PROMPT),
            ("human", "{user_request}")
        ])
        
        self.pending_confirmation = None
    
    def _initialize_api_client(self) -> None:
        """Initialize API client based on configuration."""
        if USE_EXTERNAL_API:
            try:
                from external_api import FHIRClient
                self.api_client = FHIRClient()
                self.logger.logger.info("✓ Using EXTERNAL FHIR API client")
            except Exception as e:
                self.logger.logger.warning(
                    f"⚠ Failed to initialize FHIR client: {e}. Falling back to MockAPI."
                )
                self.api_client = MockAPI()
                self.logger.logger.info("✓ Using MockAPI (fallback)")
        else:
            self.api_client = MockAPI()
            self.logger.logger.info("✓ Using MockAPI (configured)")
    
    def _call_llm_with_retry(self, messages: List, max_retries: int = 3) -> str:
        """Call LLM with retry logic."""
        for attempt in range(max_retries):
            try:
                response = self.llm.invoke(messages)
                return response.content
            except Exception as e:
                self.logger.log_error(f"LLM call failed (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    raise
                time.sleep(1)  # Wait before retry
        raise Exception("LLM call failed after all retries")
    
    def _execute_function(self, function_name: str, parameters: Dict[str, Any]) -> Any:
        """Execute a function with the API client."""
        function_map = {
            "search_patient": self.api_client.search_patient,
            "get_patient_info": self.api_client.get_patient_info,
            "get_lab_results": self.api_client.get_lab_results,
            "find_available_slots": self.api_client.find_available_slots,
            "schedule_appointment": self.api_client.schedule_appointment,
            "check_insurance": self.api_client.check_insurance,
        }
        
        if function_name not in function_map:
            raise ValueError(f"Unknown function: {function_name}")
        
        func = function_map[function_name]
        return func(**parameters)
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response to extract function call."""
        self.logger.logger.debug(f"Parsing LLM response: {response}")
        
        # Try to extract JSON
        try:
            # Remove markdown code blocks if present
            cleaned = re.sub(r'```json\s*|\s*```', '', response)
            cleaned = cleaned.strip()
            
            # Find JSON object
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
        except json.JSONDecodeError as e:
            self.logger.log_error(f"JSON decode error: {e}")
        
        # Fallback
        self.logger.log_error(f"Could not parse LLM response: {response}")
        return {
            "function": "none",
            "parameters": {},
            "reasoning": "Could not understand the request"
        }
    
    def _execute_workflow(self, steps: List[WorkflowStep]) -> str:
        """Execute a multi-step workflow."""
        results = []
        output_parts = []
        
        for i, step in enumerate(steps):
            try:
                # Show progress
                progress = self.formatter.format_workflow_step(i + 1, len(steps), step.description)
                self.logger.logger.info(progress)
                
                # Resolve dependencies
                params = self.planner.resolve_dependencies(step, results)
                
                # Validate parameters
                self.validator.validate(step.function, params)
                
                # Execute function
                result = self._execute_function(step.function, params)
                results.append(result)
                
                # Log result
                self.logger.log_function_result(step.function, True, result)
                
                # Format result for this step
                formatted = self.formatter.format(step.function, result, params.get('dry_run', False))
                output_parts.append(f"\n{progress}\n{formatted}")
                
                # Special handling for search results
                if step.function == 'search_patient' and isinstance(result, list):
                    if len(result) > 1:
                        # Multiple patients found - stop workflow
                        return output_parts[0]
                    elif len(result) == 0:
                        return "No patients found. Please check the name and try again."
                
            except ValidationError as e:
                self.logger.log_validation_error(step.function, str(e))
                return f"Workflow failed at step {i + 1}: {str(e)}"
            except Exception as e:
                self.logger.log_error(f"Workflow step {i + 1} failed: {str(e)}")
                return f"Workflow failed at step {i + 1}: {self.formatter.format_error(e)}"
        
        # Combine all output parts
        return "\n".join(output_parts)
    
    def process_request(self, user_message: str) -> str:
        """
        Process user request with enhanced features.
        
        Args:
            user_message: Natural language request
            
        Returns:
            Agent's response with function results
        """
        self.logger.log_request(user_message)
        
        try:
            # Check for confirmation of pending action
            if self.pending_confirmation:
                if user_message.lower().strip() in ['confirm', 'yes', 'y', 'proceed', 'go ahead']:
                    # Execute the pending action
                    intent = self.pending_confirmation
                    self.pending_confirmation = None
                    
                    # Set dry_run to False
                    intent['parameters']['dry_run'] = False
                    
                    # Execute
                    result = self._execute_function(intent['function'], intent['parameters'])
                    self.logger.log_function_result(intent['function'], True, result)
                    
                    formatted = self.formatter.format(intent['function'], result, dry_run=False)
                    self.context.add_turn(user_message, formatted, intent['function'], intent['parameters'], result)
                    return formatted
                else:
                    self.pending_confirmation = None
                    return "Appointment cancelled. How else can I help you?"
            
            # Safety check on raw input first
            safety_check = self.safety_filter.check(user_message)
            if not safety_check['allowed']:
                response = f"{safety_check['reason']}\n{safety_check['suggestion']}"
                self.context.add_turn(user_message, response)
                return response
            
            # Get function descriptions
            func_descriptions = FunctionRegistry.get_function_descriptions()
            
            # Call LLM to classify intent
            messages = self.prompt.format_messages(
                function_descriptions=func_descriptions,
                user_request=user_message
            )
            llm_response = self._call_llm_with_retry(messages)
            
            # Parse response
            parsed = self._parse_llm_response(llm_response)
            function_name = parsed.get("function")
            parameters = parsed.get("parameters", {})
            reasoning = parsed.get("reasoning", "")
            
            self.logger.logger.debug(f"Parsed intent: {parsed}")
            
            # Handle no function case
            if function_name == "none" or not function_name:
                response = f"I'm not sure how to help with that. {reasoning}"
                self.context.add_turn(user_message, response)
                return response
            
            # Validate function exists
            if not FunctionRegistry.function_exists(function_name):
                response = f"I tried to call an unknown function: {function_name}"
                self.context.add_turn(user_message, response)
                return response
            
            # Resolve context references
            intent = {"function": function_name, "parameters": parameters}
            intent = self.context.resolve_references(user_message, intent)
            parameters = intent['parameters']
            
            # Safety check on intent
            safety_check = self.safety_filter.check(user_message, intent)
            if not safety_check['allowed']:
                response = f"{safety_check['reason']}\n{safety_check['suggestion']}"
                self.context.add_turn(user_message, response)
                return response
            
            # Log function call
            self.logger.log_function_call(function_name, parameters)
            
            # Check if multi-step workflow needed
            if self.planner.needs_multi_step(function_name, parameters, user_message):
                steps = self.planner.plan_workflow(function_name, parameters, user_message)
                
                if len(steps) > 1:
                    self.logger.logger.info(f"Executing {len(steps)}-step workflow")
                    response = self._execute_workflow(steps)
                    
                    # Store pending confirmation if dry run
                    if function_name == 'schedule_appointment' and parameters.get('dry_run', True):
                        self.pending_confirmation = intent
                    
                    self.context.add_turn(user_message, response, function_name, parameters)
                    return response
            
            # Single function execution
            # Validate parameters
            try:
                self.validator.validate(function_name, parameters)
            except ValidationError as e:
                self.logger.log_validation_error(function_name, str(e))
                response = f"Parameter validation failed: {str(e)}"
                self.context.add_turn(user_message, response)
                return response
            
            # Execute function
            result = self._execute_function(function_name, parameters)
            self.logger.log_function_result(function_name, True, result)
            
            # Format response
            formatted = self.formatter.format(function_name, result, parameters.get('dry_run', False))
            
            # Store pending confirmation if dry run appointment
            if function_name == 'schedule_appointment' and parameters.get('dry_run', True):
                self.pending_confirmation = intent
            
            # Add to context
            self.context.add_turn(user_message, formatted, function_name, parameters, result)
            
            self.logger.log_agent_response(formatted)
            return formatted
            
        except Exception as e:
            error_msg = self.formatter.format_error(e)
            self.logger.log_error(str(e))
            self.context.add_turn(user_message, error_msg)
            return error_msg
    
    def reset(self) -> None:
        """Reset conversation context."""
        self.context.clear()
        self.pending_confirmation = None
        self.logger.logger.info("Conversation reset")
    
    def get_context_summary(self) -> str:
        """Get conversation context summary."""
        return self.context.get_context_summary()