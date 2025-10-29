"""Custom exceptions for SCELLECTOR"""


class SCELLECTORError(Exception):
    """Base exception for SCELLECTOR-related errors"""
    pass


class PathError(SCELLECTORError):
    """Raised when there are path-related issues"""
    pass


class SchemaValidationError(SCELLECTORError):
    """Raised when schema validation fails"""
    pass


class ProjectError(SCELLECTORError):
    """Raised when there are project-related issues"""
    pass


class LLMError(SCELLECTORError):
    """Raised when there are LLM-related issues"""
    pass