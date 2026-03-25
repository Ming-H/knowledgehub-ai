"""
Custom exceptions for KnowledgeHub AI.
"""

from typing import Any, Dict, Optional


class KnowledgeHubException(Exception):
    """Base exception for all KnowledgeHub AI exceptions."""

    def __init__(
        self,
        message: str,
        error_code: str = "UNKNOWN_ERROR",
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


# Authentication Exceptions
class AuthenticationError(KnowledgeHubException):
    """Raised when authentication fails."""

    def __init__(
        self,
        message: str = "Authentication failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="AUTH_ERROR",
            status_code=401,
            details=details,
        )


class InvalidCredentialsError(AuthenticationError):
    """Raised when credentials are invalid."""

    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message=message)


class TokenExpiredError(AuthenticationError):
    """Raised when token has expired."""

    def __init__(self, message: str = "Token has expired"):
        super().__init__(message=message)


class InvalidTokenError(AuthenticationError):
    """Raised when token is invalid."""

    def __init__(self, message: str = "Invalid token"):
        super().__init__(message=message)


# Authorization Exceptions
class AuthorizationError(KnowledgeHubException):
    """Raised when authorization fails."""

    def __init__(
        self,
        message: str = "Access denied",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="AUTHZ_ERROR",
            status_code=403,
            details=details,
        )


class PermissionDeniedError(AuthorizationError):
    """Raised when user lacks required permissions."""

    def __init__(self, resource: str = "resource", action: str = "access"):
        super().__init__(message=f"Permission denied to {action} {resource}")


# Resource Exceptions
class NotFoundError(KnowledgeHubException):
    """Raised when a resource is not found."""

    def __init__(
        self,
        resource: str = "Resource",
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        message = f"{resource} not found"
        if resource_id:
            message = f"{resource} with id '{resource_id}' not found"
        super().__init__(
            message=message,
            error_code="NOT_FOUND",
            status_code=404,
            details=details,
        )


class AlreadyExistsError(KnowledgeHubException):
    """Raised when a resource already exists."""

    def __init__(
        self,
        resource: str = "Resource",
        field: Optional[str] = None,
        value: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        message = f"{resource} already exists"
        if field and value:
            message = f"{resource} with {field}='{value}' already exists"
        super().__init__(
            message=message,
            error_code="ALREADY_EXISTS",
            status_code=409,
            details=details,
        )


# Validation Exceptions
class ValidationError(KnowledgeHubException):
    """Raised when validation fails."""

    def __init__(
        self,
        message: str = "Validation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            status_code=422,
            details=details,
        )


class InvalidFileTypeError(ValidationError):
    """Raised when file type is not supported."""

    def __init__(self, file_type: str, supported_types: list):
        super().__init__(
            message=f"File type '{file_type}' is not supported",
            details={"supported_types": supported_types},
        )


class FileTooLargeError(ValidationError):
    """Raised when file exceeds size limit."""

    def __init__(self, size_mb: float, max_size_mb: int):
        super().__init__(
            message=f"File size {size_mb:.2f}MB exceeds maximum allowed size of {max_size_mb}MB",
            details={"max_size_mb": max_size_mb, "actual_size_mb": size_mb},
        )


# Processing Exceptions
class ProcessingError(KnowledgeHubException):
    """Raised when document processing fails."""

    def __init__(
        self,
        message: str = "Processing failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            error_code="PROCESSING_ERROR",
            status_code=500,
            details=details,
        )


class DocumentParsingError(ProcessingError):
    """Raised when document parsing fails."""

    def __init__(self, filename: str, reason: str = "Unknown error"):
        super().__init__(
            message=f"Failed to parse document '{filename}': {reason}",
            details={"filename": filename, "reason": reason},
        )


class EmbeddingError(ProcessingError):
    """Raised when embedding generation fails."""

    def __init__(self, reason: str = "Unknown error"):
        super().__init__(
            message=f"Failed to generate embeddings: {reason}",
            details={"reason": reason},
        )


# External Service Exceptions
class ExternalServiceError(KnowledgeHubException):
    """Raised when an external service fails."""

    def __init__(
        self,
        service: str,
        message: str = "External service error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=f"{service}: {message}",
            error_code="EXTERNAL_SERVICE_ERROR",
            status_code=503,
            details=details,
        )


class LLMError(ExternalServiceError):
    """Raised when LLM request fails."""

    def __init__(self, message: str = "LLM request failed"):
        super().__init__(service="LLM", message=message)


class VectorStoreError(ExternalServiceError):
    """Raised when vector store operation fails."""

    def __init__(self, message: str = "Vector store operation failed"):
        super().__init__(service="VectorStore", message=message)


class DatabaseError(ExternalServiceError):
    """Raised when database operation fails."""

    def __init__(self, message: str = "Database operation failed"):
        super().__init__(service="Database", message=message)


# Rate Limiting Exceptions
class RateLimitExceededError(KnowledgeHubException):
    """Raised when rate limit is exceeded."""

    def __init__(
        self,
        retry_after: int = 60,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message="Rate limit exceeded. Please try again later.",
            error_code="RATE_LIMIT_EXCEEDED",
            status_code=429,
            details={"retry_after": retry_after, **(details or {})},
        )
