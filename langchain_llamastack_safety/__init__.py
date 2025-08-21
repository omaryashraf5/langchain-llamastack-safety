"""
LangChain Llama Stack Safety - AI-powered content safety checking

This package provides comprehensive content safety checking capabilities using
LangChain and Llama Stack safety shields.
"""

__version__ = "0.1.0"
__author__ = "LangChain Llama Stack Safety Team"

# Import main classes and functions for easy access
from .core.safety_checker import LlamaStackSafetyChecker, SafetyResult, SafetyViolationType
from .core.document_loader import load_document, load_pdf, load_from_url
from .core.client import create_safety_client
from .utils.helpers import check_content_safety, check_document_safety, check_conversation_safety, check_content_safety_with_model, check_content_safety_multi_model, get_available_safety_models

# Version info
VERSION = __version__

# Main API exports
__all__ = [
    # Core classes
    'LlamaStackSafetyChecker',
    'SafetyResult',
    'SafetyViolationType',

    # Document loading
    'load_document',
    'load_pdf',
    'load_from_url',

    # Client creation
    'create_safety_client',

    # Helper functions
    'check_content_safety',
    'check_document_safety',
    'check_conversation_safety',
    'check_content_safety_with_model',
    'check_content_safety_multi_model',
    'get_available_safety_models',

    # Version
    'VERSION',
]
