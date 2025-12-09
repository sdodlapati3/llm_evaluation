"""
Core evaluation components for LLM evaluation framework.

This module provides the main evaluation orchestration, dataset management,
evaluation engines, and metrics computation for LLM benchmarking.

Canonical Exports:
    - EvaluationOrchestrator: Main orchestrator for evaluation workflows
    - EnhancedDatasetManager: Dataset loading and management
    - EvaluationEngine: Core evaluation logic
    - EvaluationMetrics: Metrics computation and aggregation
    - LivePerformanceMonitor: Real-time GPU/memory monitoring
"""

from .orchestrator import EvaluationOrchestrator
from .dataset_manager import EnhancedDatasetManager
from .evaluation_engine import EvaluationEngine
from .metrics import EvaluationMetrics, evaluate_dataset_predictions, print_evaluation_summary
from .performance_monitor import LivePerformanceMonitor
from .dataset_registry import DatasetRegistry, DatasetInfo
from .dataset_loader import DatasetLoader
from .dataset_processor import DatasetProcessor
from .result_processor import ResultProcessor
from .reporting import ResultsManager

__all__ = [
    # Core orchestration
    "EvaluationOrchestrator",
    
    # Dataset management
    "EnhancedDatasetManager",
    "DatasetRegistry",
    "DatasetInfo",
    "DatasetLoader",
    "DatasetProcessor",
    
    # Evaluation
    "EvaluationEngine",
    "EvaluationMetrics",
    "evaluate_dataset_predictions",
    "print_evaluation_summary",
    
    # Monitoring and reporting
    "LivePerformanceMonitor",
    "ResultProcessor",
    "ResultsManager",
]
