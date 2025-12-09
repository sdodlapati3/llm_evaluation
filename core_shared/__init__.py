"""
Core shared components for hybrid evaluation architecture.

This module provides interfaces, base classes, and shared data structures
used by both lightweight and distributed evaluation engines.

NOTE: Some components in this module are deprecated in favor of canonical
      implementations elsewhere. See deprecation warnings in submodules.

Submodules:
    - interfaces: Core evaluation interfaces (EvaluationRequest, EvaluationResult, etc.)
    - model_registry: [DEPRECATED] Use configs.model_registry instead
    - orchestration: [DEPRECATED] Use evaluation.orchestrator instead
"""

from .interfaces import (
    EvaluationRequest,
    EvaluationResult,
    EvaluationEngine,
    ResourceRequirements,
    EngineCapabilities,
    EngineType,
)

__all__ = [
    # Core interfaces (still canonical)
    "EvaluationRequest",
    "EvaluationResult",
    "EvaluationEngine",
    "ResourceRequirements",
    "EngineCapabilities",
    "EngineType",
]
