"""
Orchestration layer for hybrid evaluation architecture.

DEPRECATED: This module is deprecated and will be removed in v2.0.
============================================================

Use the canonical implementation instead:
    - evaluation.orchestrator.EvaluationOrchestrator

This module provided a more sophisticated orchestrator with hybrid engine
routing, but the canonical implementation in evaluation/orchestrator.py
is the one actually used by the evaluation pipeline.

The canonical orchestrator is in:
    - evaluation/orchestrator.py (EvaluationOrchestrator class)

For distributed evaluation, use:
    - engines/distributed/distributed_orchestrator.py
"""

import warnings

warnings.warn(
    "core_shared.orchestration is deprecated and will be removed in v2.0. "
    "Use 'evaluation.orchestrator.EvaluationOrchestrator' instead.",
    DeprecationWarning,
    stacklevel=2
)

from .evaluation_orchestrator import EvaluationOrchestrator, OrchestratorConfig

__all__ = [
    'EvaluationOrchestrator',
    'OrchestratorConfig'
]