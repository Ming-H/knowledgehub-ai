"""
Core module for KnowledgeHub AI.
"""

from src.core.exceptions import (
    AlreadyExistsError,
    AuthenticationError,
    AuthorizationError,
    DatabaseError,
    DocumentParsingError,
    EmbeddingError,
    ExternalServiceError,
    FileTooLargeError,
    InvalidCredentialsError,
    InvalidFileTypeError,
    InvalidTokenError,
    KnowledgeHubException,
    LLMError,
    NotFoundError,
    PermissionDeniedError,
    ProcessingError,
    RateLimitExceededError,
    TokenExpiredError,
    ValidationError,
    VectorStoreError,
)
from src.core.middleware import RateLimitMiddleware, RequestLoggingMiddleware
from src.core.security import (
    create_access_token,
    create_refresh_token,
    create_token_pair,
    decode_token,
    get_password_hash,
    verify_password,
)

__all__ = [
    # Exceptions
    "KnowledgeHubException",
    "AuthenticationError",
    "InvalidCredentialsError",
    "TokenExpiredError",
    "InvalidTokenError",
    "AuthorizationError",
    "PermissionDeniedError",
    "NotFoundError",
    "AlreadyExistsError",
    "ValidationError",
    "InvalidFileTypeError",
    "FileTooLargeError",
    "ProcessingError",
    "DocumentParsingError",
    "EmbeddingError",
    "ExternalServiceError",
    "LLMError",
    "VectorStoreError",
    "DatabaseError",
    "RateLimitExceededError",
    # Middleware
    "RequestLoggingMiddleware",
    "RateLimitMiddleware",
    # Security
    "verify_password",
    "get_password_hash",
    "create_access_token",
    "create_refresh_token",
    "create_token_pair",
    "decode_token",
]
