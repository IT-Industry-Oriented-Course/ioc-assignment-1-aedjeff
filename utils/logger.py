"""Structured logging for healthcare agent audit trail."""

import json
import logging
from datetime import datetime
from typing import Any, Dict, Optional
from config import LOG_FILE, LOGGING_LEVEL


class HealthcareLogger:
    """Structured logger for audit trail compliance."""
    
    def __init__(self, log_file: str = LOG_FILE):
        """Initialize healthcare logger."""
        self.log_file = log_file
        self._setup_logger()
    
    def _setup_logger(self) -> None:
        """Configure logging system."""
        self.logger = logging.getLogger("healthcare_agent")
        self.logger.setLevel(getattr(logging, LOGGING_LEVEL))
        self.logger.handlers = []
        
        # File handler for audit log
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, LOGGING_LEVEL))
        
        # Format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def log_request(self, user_request: str) -> None:
        """Log incoming user request."""
        self.logger.info(f"USER REQUEST: {user_request}")
    
    def log_function_call(
        self,
        function_name: str,
        parameters: Dict[str, Any],
        status: str = "initiated"
    ) -> None:
        """Log function call with parameters."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "function_call",
            "function": function_name,
            "parameters": parameters,
            "status": status
        }
        self.logger.info(f"FUNCTION CALL: {json.dumps(log_entry)}")
    
    def log_function_result(
        self,
        function_name: str,
        success: bool,
        result: Optional[Any] = None,
        error: Optional[str] = None
    ) -> None:
        """Log function execution result."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "function_result",
            "function": function_name,
            "status": "success" if success else "failure",
        }
        
        if success and result is not None:
            if isinstance(result, list):
                log_entry["result_summary"] = f"Returned {len(result)} items"
            elif isinstance(result, dict):
                log_entry["result_summary"] = f"Returned {len(result)} fields"
            else:
                log_entry["result_summary"] = "Returned result"
        
        if error:
            log_entry["error"] = error
        
        self.logger.info(f"FUNCTION RESULT: {json.dumps(log_entry)}")
    
    def log_validation_error(self, function_name: str, error: str) -> None:
        """Log validation error."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "validation_error",
            "function": function_name,
            "error": error
        }
        self.logger.warning(f"VALIDATION ERROR: {json.dumps(log_entry)}")
    
    def log_agent_response(self, response: str) -> None:
        """Log agent's response to user."""
        self.logger.info(f"AGENT RESPONSE: {response[:200]}...")
    
    def log_error(self, error: str) -> None:
        """Log general error."""
        self.logger.error(f"ERROR: {error}")
    
    def log_session_start(self) -> None:
        """Log session start."""
        self.logger.info("=" * 80)
        self.logger.info("SESSION STARTED")
        self.logger.info("=" * 80)
    
    def log_session_end(self) -> None:
        """Log session end."""
        self.logger.info("=" * 80)
        self.logger.info("SESSION ENDED")
        self.logger.info("=" * 80)


# Global logger instance
_logger_instance: Optional[HealthcareLogger] = None


def get_logger() -> HealthcareLogger:
    """Get global logger instance."""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = HealthcareLogger()
    return _logger_instance