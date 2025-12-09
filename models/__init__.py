"""
Model implementations and registry for LLM evaluation framework.

This module provides the ModelRegistry for managing model creation functions,
base model implementations, and model-specific implementations.

Canonical Exports:
    - ModelRegistry: Central registry for model creation functions
    - get_model_registry: Function to get the singleton registry instance
    - BaseModelImplementation: Abstract base class for model implementations
    - create_generic_model: Generic model creation function
"""

from .registry import (
    ModelRegistry,
    get_model_registry,
    create_generic_model,
)

from .base_model import (
    BaseModelImplementation,
    ModelPerformanceMetrics,
    AgentEvaluationResult,
)

__all__ = [
    # Registry
    "ModelRegistry",
    "get_model_registry",
    "create_generic_model",
    
    # Base implementation
    "BaseModelImplementation",
    "ModelPerformanceMetrics",
    "AgentEvaluationResult",
]
