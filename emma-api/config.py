"""
LTSM Analysis Configuration

Single source of truth for timing, models, pricing, and concurrency settings.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# Vertex AI Configuration (from environment)
# ============================================================================

VERTEX_PROJECT = os.environ.get("VERTEX_PROJECT", "")
VERTEX_LOCATION = os.environ.get("VERTEX_LOCATION", "us-central1")
GCS_STAGING_BUCKET = os.environ.get("GCS_STAGING_BUCKET", "")

# ============================================================================
# Timing Constants
# ============================================================================

TIMING = {
    "ACTIVE_WINDOW": 15,       # seconds
    "DEEP_WINDOW": 60,         # seconds
    "SHORT_WINDOW": 300,       # 5 minutes
    "LONG_WINDOW": 900,        # 15 minutes

    "DEEP_TRIGGER_ACTIVE_COUNT": 4,
    "SHORT_TRIGGER_DEEP_COUNT": 5,
    "LONG_TRIGGER_SHORT_COUNT": 3,

    "MAX_CONCURRENT_REQUESTS": 5,
    "MAX_CONCURRENT_REQUESTS_VERTEX": 30,
    "MAX_CONCURRENT_REQUESTS_VERTEX_PIPELINED": 30,
    "BATCH_DELAY_MS": 500,
    "BATCH_DELAY_MS_VERTEX": 50,
    "MAX_RETRIES": 5,
    "RETRY_BASE_DELAY_MS": 2000,
}

# ============================================================================
# Model Configuration
# ============================================================================

GEMINI_MODELS = {
    "ACTIVE_THINKING": "gemini-2.5-flash",
    "DEEP_THOUGHT": "gemini-2.5-pro",
    "SHORT_TERM": "gemini-2.5-pro",
    "LONG_TERM": "gemini-2.5-pro",
    "CONSOLIDATION": "gemini-2.5-pro",
    "VERIFICATION": "gemini-2.5-pro",
    "NARRATIVE": "gemini-2.5-flash",
}

MODEL_CONFIG = {
    "active": {"temperature": 0.3, "top_p": 0.9, "max_output_tokens": 8192},
    "deep": {"temperature": 0.3, "top_p": 0.9, "max_output_tokens": 16384},
    "short": {"temperature": 0.2, "top_p": 0.85, "max_output_tokens": 8192},
    "long": {"temperature": 0.2, "top_p": 0.85, "max_output_tokens": 16384},
    "synthesis": {"temperature": 0.1, "top_p": 0.8, "max_output_tokens": 16384},
    "consolidation": {"temperature": 0.1, "top_p": 0.8, "max_output_tokens": 32768},
    "verification": {"temperature": 0.1, "top_p": 0.8, "max_output_tokens": 32768},
    "narrative": {"temperature": 0.3, "top_p": 0.85, "max_output_tokens": 8192},
}

# ============================================================================
# Pricing per million tokens
# ============================================================================

MODEL_PRICING = {
    "gemini-2.5-flash": {"input": 0.30, "output": 2.50},
    "gemini-2.5-pro": {"input": 1.25, "output": 10.00},
    "gemini-3-pro-preview": {"input": 2.00, "output": 12.00},
    "gemini-3-flash-preview": {"input": 0.50, "output": 3.00},
}
