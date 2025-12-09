"""
Core shared interfaces for hybrid evaluation architecture.

This module provides abstract base classes and data structures
that are shared between lightweight and distributed evaluation engines.

These interfaces are the CANONICAL definitions used by the engines/ package.
"""

from .evaluation_interfaces import (
    EvaluationRequest,
    EvaluationResult,
    EvaluationEngine,
    ResourceRequirements,
    EngineCapabilities,
    EngineType,
    ResourceType,
    EngineRegistry,
)

__all__ = [
    'EvaluationRequest',
    'EvaluationResult', 
    'EvaluationEngine',
    'ResourceRequirements',
    'EngineCapabilities',
    'EngineType',
    'ResourceType',
    'EngineRegistry',
]