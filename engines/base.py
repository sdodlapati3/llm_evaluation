"""
Base interfaces for evaluation engines.

This module re-exports the canonical interfaces from core_shared.interfaces
to provide a cleaner import path for engine implementations.

These interfaces define the contract that all evaluation engines must follow,
enabling the hybrid architecture to route requests appropriately.

Usage:
    from engines.base import (
        EvaluationEngine,
        EvaluationRequest,
        EvaluationResult,
        EngineCapabilities,
        EngineType,
        ResourceRequirements,
    )
"""

# Re-export from canonical location
from core_shared.interfaces import (
    EvaluationEngine,
    EvaluationRequest,
    EvaluationResult,
    EngineCapabilities,
    EngineType,
    ResourceRequirements,
    ResourceType,
    EngineRegistry,
)

__all__ = [
    # Core engine interface
    "EvaluationEngine",
    
    # Request/Response types
    "EvaluationRequest",
    "EvaluationResult",
    
    # Configuration types
    "EngineCapabilities",
    "EngineType",
    "ResourceRequirements",
    "ResourceType",
    
    # Registry
    "EngineRegistry",
]
