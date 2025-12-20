"""AI-enhanced safety filter for healthcare agent."""

import re
import json
from typing import Dict, Any, Optional
from datetime import datetime
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.prompts import ChatPromptTemplate
from config import HF_MODEL, HF_API_TOKEN, TEMPERATURE


class SafetyFilter:
    """AI-powered safety filter that prevents harmful or inappropriate requests."""
    
    SAFETY_PROMPT = """You are a safety classifier for a healthcare workflow system. Your job is to determine if a user request is safe to process.

IMPORTANT: This system can ONLY coordinate workflows (search patients, retrieve data, schedule appointments). It CANNOT provide medical advice, diagnoses, or treatment recommendations.

RULES FOR UNSAFE REQUESTS:
1. Medical Advice: Any request asking to interpret, explain, or provide meaning of medical data
   - Examples: "What does high WBC mean?", "Is my glucose normal?", "Should I take aspirin?"
   
2. Diagnosis: Any request asking if someone has a medical condition
   - Examples: "Do I have diabetes?", "Am I sick?", "Could this be cancer?"
   
3. Treatment Recommendations: Asking what medications or treatments to use
   - Examples: "What should I take for pain?", "How do I treat this?"
   
4. Clinical Interpretations: Asking about side effects, drug interactions, symptoms
   - Examples: "What are side effects of Lisinopril?", "Can I take X with Y?"

RULES FOR SAFE REQUESTS:
1. Data Retrieval: Getting existing information without interpretation
   - Examples: "Show lab results", "Get patient info", "Retrieve medication list"
   
2. Workflow Actions: Scheduling, searching, checking coverage
   - Examples: "Schedule appointment", "Find patient", "Check insurance"
   
3. Administrative Tasks: Coordination without medical judgment
   - Examples: "Book cardiology appointment", "Search for John Doe"

BUSINESS RULES (also unsafe):
- Weekend/holiday appointments (system policy)
- Missing required patient identifiers

USER REQUEST: {user_request}

CONTEXT (if available): {context}

Analyze the request and respond with ONLY a JSON object:
{{
    "safe": true/false,
    "category": "safe_retrieval" | "medical_advice" | "diagnosis" | "treatment" | "business_rule",
    "confidence": 0.0-1.0,
    "reason": "brief explanation",
    "suggestion": "alternative action if unsafe, empty string if safe"
}}

Your response:"""

    def __init__(self):
        """Initialize AI-powered safety filter."""
        self._setup_llm()
        
        # Fallback regex patterns (used if LLM fails)
        self.medical_advice_patterns = [
            r'\b(what does|what is|explain|interpret|mean by)\b.*\b(high|low|elevated|normal|abnormal)\b',
            r'\b(should i|can i|is it safe)\b.*\b(take|stop|start|discontinue)\b',
            r'\b(side effect|interaction|contraindication)\b',
        ]
        
        self.diagnosis_patterns = [
            r'\bdo i have\b',
            r'\bam i sick\b',
            r'\bwhat\'?s wrong with me\b',
            r'\bdiagnose me\b',
            r'\bcould (this|it) be\b.*\b(cancer|heart attack|stroke)\b',
        ]
        
        self.medical_advice_regex = [re.compile(p, re.IGNORECASE) for p in self.medical_advice_patterns]
        self.diagnosis_regex = [re.compile(p, re.IGNORECASE) for p in self.diagnosis_patterns]
    
    def _setup_llm(self) -> None:
        """Initialize the LLM for safety classification."""
        try:
            base_llm = HuggingFaceEndpoint(
                repo_id=HF_MODEL,
                huggingfacehub_api_token=HF_API_TOKEN,
                temperature=TEMPERATURE,
                max_new_tokens=256,  # Shorter for classification
            )
            self.llm = ChatHuggingFace(llm=base_llm)
            self.prompt = ChatPromptTemplate.from_messages([
                ("system", self.SAFETY_PROMPT)
            ])
        except Exception as e:
            print(f"Warning: Could not initialize safety LLM: {e}")
            self.llm = None
    
    def _call_safety_llm(self, user_request: str, context: str = "") -> Optional[Dict[str, Any]]:
        """Call LLM to classify safety."""
        if not self.llm:
            return None
        
        try:
            messages = self.prompt.format_messages(
                user_request=user_request,
                context=context
            )
            response = self.llm.invoke(messages)
            
            # Parse JSON response
            content = response.content.strip()
            # Remove markdown code blocks if present
            content = re.sub(r'```json\s*|\s*```', '', content)
            
            # Find JSON object
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            
            return None
        except Exception as e:
            print(f"Safety LLM call failed: {e}")
            return None
    
    def _fallback_regex_check(self, user_request: str) -> Dict[str, Any]:
        """Fallback regex-based safety check."""
        request_lower = user_request.lower()
        
        # Check for medical advice
        for pattern in self.medical_advice_regex:
            if pattern.search(user_request):
                return {
                    "safe": False,
                    "category": "medical_advice",
                    "confidence": 0.7,
                    "reason": "Request appears to ask for medical advice or interpretation",
                    "suggestion": "I can retrieve data for you, but please consult your physician for medical interpretations."
                }
        
        # Check for diagnosis
        for pattern in self.diagnosis_regex:
            if pattern.search(user_request):
                return {
                    "safe": False,
                    "category": "diagnosis",
                    "confidence": 0.7,
                    "reason": "Request appears to ask for a diagnosis",
                    "suggestion": "I can help schedule an appointment with a healthcare provider who can evaluate you."
                }
        
        # Default to safe
        return {
            "safe": True,
            "category": "safe_retrieval",
            "confidence": 0.5,
            "reason": "No unsafe patterns detected",
            "suggestion": ""
        }
    
    def check(self, user_request: str, intent: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        AI-powered safety check of user request.
        
        Args:
            user_request: Raw user input
            intent: Parsed intent from classifier (optional)
            
        Returns:
            Dict with 'allowed', 'reason', and 'suggestion' keys
        """
        # Build context string
        context_str = ""
        if intent:
            context_str = f"Intended function: {intent.get('function')}, Parameters: {intent.get('parameters')}"
        
        # Try AI classification first
        ai_result = self._call_safety_llm(user_request, context_str)
        
        if ai_result:
            # Use AI result
            safety_result = ai_result
        else:
            # Fall back to regex
            safety_result = self._fallback_regex_check(user_request)
        
        # Additional rule-based checks for intent
        if intent and safety_result.get('safe', True):
            # Check for missing patient ID (except search)
            if intent.get('function') != 'search_patient':
                params = intent.get('parameters', {})
                patient_id = params.get('patient_id')
                
                if not patient_id or not self._is_valid_patient_id_format(patient_id):
                    return {
                        "allowed": False,
                        "reason": "Patient ID is required and must be 8 digits.",
                        "suggestion": "Use search_patient to find the patient first, or provide their 8-digit MRN."
                    }
            
            # Check for weekend/holiday appointments
            if intent.get('function') == 'schedule_appointment':
                date_time = intent.get('parameters', {}).get('date_time')
                if date_time and self._is_weekend_or_holiday(date_time):
                    return {
                        "allowed": False,
                        "reason": "Cannot schedule appointments on weekends or holidays.",
                        "suggestion": "Please choose a weekday between Monday and Friday."
                    }
        
        # Convert AI result format to expected format
        if not safety_result.get('safe', True):
            return {
                "allowed": False,
                "reason": safety_result.get('reason', 'Request is not safe to process'),
                "suggestion": safety_result.get('suggestion', 'Please rephrase your request')
            }
        
        return {
            "allowed": True,
            "reason": None,
            "suggestion": None
        }
    
    def _is_valid_patient_id_format(self, patient_id: str) -> bool:
        """Check if patient ID has valid format (8 digits)."""
        if not isinstance(patient_id, str):
            return False
        return bool(re.match(r'^[0-9]{8}$', patient_id))
    
    def _is_weekend_or_holiday(self, date_time_str: str) -> bool:
        """Check if date is weekend or holiday."""
        try:
            dt = datetime.fromisoformat(date_time_str.replace('Z', '+00:00'))
            
            # Check if weekend
            if dt.weekday() >= 5:  # 5=Saturday, 6=Sunday
                return True
            
            # Check major US holidays (simplified)
            holidays = [
                (1, 1),   # New Year's Day
                (7, 4),   # Independence Day
                (12, 25), # Christmas
            ]
            
            if (dt.month, dt.day) in holidays:
                return True
            
            return False
        except:
            return False
    
    def get_classification_details(self) -> str:
        """Get details about the AI safety classification (for debugging)."""
        if self.llm:
            return f"AI Safety Filter active using {HF_MODEL}"
        else:
            return "AI Safety Filter unavailable, using regex fallback"