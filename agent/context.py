"""Conversation context management for the healthcare agent."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ConversationTurn:
    """A single turn in the conversation."""
    timestamp: datetime
    user_message: str
    agent_response: str
    function_called: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None


class ConversationContext:
    """Manages conversation history and context resolution."""
    
    def __init__(self, max_history: int = 3):
        """
        Initialize conversation context.
        
        Args:
            max_history: Maximum number of turns to keep in memory
        """
        self.max_history = max_history
        self.history: List[ConversationTurn] = []
        self.current_patient_id: Optional[str] = None
        self.current_patient_name: Optional[str] = None
    
    def add_turn(
        self,
        user_message: str,
        agent_response: str,
        function_called: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        result: Optional[Any] = None
    ) -> None:
        """Add a conversation turn to history."""
        turn = ConversationTurn(
            timestamp=datetime.now(),
            user_message=user_message,
            agent_response=agent_response,
            function_called=function_called,
            parameters=parameters,
            result=result
        )
        
        self.history.append(turn)
        
        # Keep only recent history
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
        
        # Update current patient if applicable
        if function_called == 'search_patient' and result:
            if isinstance(result, list) and len(result) > 0:
                self.current_patient_id = result[0].get('patient_id')
                self.current_patient_name = result[0].get('name')
        elif function_called == 'get_patient_info' and result:
            self.current_patient_id = result.get('patient_id')
            self.current_patient_name = result.get('name')
    
    def resolve_references(self, user_message: str, parsed_intent: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolve pronouns and references using conversation history.
        
        Args:
            user_message: Current user message
            parsed_intent: Parsed intent from classifier
            
        Returns:
            Updated intent with resolved references
        """
        message_lower = user_message.lower()
        
        # Resolve patient references
        if self.current_patient_id:
            # Check for pronouns/references
            references = ['them', 'him', 'her', 'that patient', 'this patient', 'the patient']
            has_reference = any(ref in message_lower for ref in references)
            
            # If function needs patient_id but doesn't have one, and we have context
            params = parsed_intent.get('parameters', {})
            if parsed_intent.get('function') != 'search_patient':
                if not params.get('patient_id') and has_reference:
                    params['patient_id'] = self.current_patient_id
                    parsed_intent['parameters'] = params
        
        return parsed_intent
    
    def get_context_summary(self) -> str:
        """Get a summary of recent conversation context."""
        if not self.history:
            return "No conversation history."
        
        summary = "Recent conversation:\n"
        for turn in self.history[-2:]:  # Last 2 turns
            summary += f"- User: {turn.user_message[:50]}...\n"
            if turn.function_called:
                summary += f"  Function: {turn.function_called}\n"
        
        if self.current_patient_name:
            summary += f"\nCurrent patient: {self.current_patient_name} (ID: {self.current_patient_id})"
        
        return summary
    
    def clear(self) -> None:
        """Clear conversation context."""
        self.history = []
        self.current_patient_id = None
        self.current_patient_name = None
    
    def is_follow_up(self, user_message: str) -> bool:
        """Check if message is a follow-up to previous context."""
        if not self.history:
            return False
        
        # Check for follow-up indicators
        follow_up_patterns = [
            'what about', 'how about', 'and also', 'also', 
            'yes', 'confirm', 'ok', 'proceed', 'go ahead'
        ]
        
        message_lower = user_message.lower().strip()
        return any(pattern in message_lower for pattern in follow_up_patterns)
    
    def get_last_function_result(self) -> Optional[Any]:
        """Get the result from the last function call."""
        if not self.history:
            return None
        
        for turn in reversed(self.history):
            if turn.result is not None:
                return turn.result
        
        return None