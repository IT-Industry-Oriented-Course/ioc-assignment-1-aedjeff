"""Configuration settings for the healthcare agent."""

import os
from typing import Literal
from dotenv import load_dotenv

load_dotenv()

# HuggingFace Settings
# Using free models - no API key needed for inference API
HF_MODEL = "meta-llama/Llama-3.1-8B-Instruct"  # Free model on HF
HF_API_TOKEN = os.getenv("HUGGINGFACE_API_KEY", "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")  # Optional, for higher rate limits
TEMPERATURE = 0.1
MAX_TOKENS = 1024

# Alternative free models you can use:
# - "google/flan-t5-large" (smaller, faster)
# - "tiiuae/falcon-7b-instruct" (good quality)
# - "HuggingFaceH4/zephyr-7b-beta" (chat optimized)

# API Configuration
USE_EXTERNAL_API = os.getenv("USE_EXTERNAL_API", "true").lower() == "true"
FHIR_BASE_URL = os.getenv("FHIR_BASE_URL", "http://hapi.fhir.org/baseR4")

# Function Registry
FUNCTION_REGISTRY_PATH = "functions/registry.py"

# Mock Mode (deprecated - use USE_EXTERNAL_API instead)
MOCK_MODE = not USE_EXTERNAL_API

# Logging
LOGGING_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
LOG_FILE = "audit.log"

# Validation
PATIENT_ID_PATTERN = r"^[0-9]{8}$"
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M"

# Specialties
VALID_SPECIALTIES = [
    "cardiology",
    "dermatology",
    "endocrinology",
    "gastroenterology",
    "neurology",
    "oncology",
    "orthopedics",
    "pediatrics",
    "psychiatry",
    "radiology"
]

# Test Types
VALID_TEST_TYPES = ["CBC", "CMP", "lipid_panel"]

# Service Types for Insurance
VALID_SERVICE_TYPES = [
    "office_visit",
    "lab_work",
    "imaging",
    "surgery",
    "emergency",
    "specialist_consultation"
]