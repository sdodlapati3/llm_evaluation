"""
Engines Package - Comprehensive evaluation engine implementations.

This package provides multiple evaluation engines optimized for different
scenarios:

- Lightweight Engine: Single-GPU evaluation for models ≤30B parameters
- Distributed Engine: Multi-GPU tensor/pipeline parallelism for large models
- Optimization Engine: Intelligent strategy selection and performance prediction

Architecture:
    engines/
    ├── base.py              # Re-exported interfaces from core_shared
    ├── lightweight/         # Single-GPU evaluation engine
    ├── distributed/         # Multi-GPU evaluation engine
    ├── optimization/        # Strategy selection and optimization
    └── shared/              # Shared utilities (vLLM, AOT compilation)
"""

# Base interfaces (re-exported from core_shared.interfaces)
from .base import (
    EvaluationEngine,
    EvaluationRequest,
    EvaluationResult,
    EngineCapabilities,
    EngineType,
    ResourceRequirements,
)

# Phase 2: Lightweight Engine
from .lightweight.lightweight_engine import LightweightEvaluationEngine

# Phase 3: Distributed Engine  
from .distributed.distributed_engine import DistributedEvaluationEngine, MockDistributedEngine
from .distributed.multi_gpu_model_loader import MultiGPUModelLoader
from .distributed.distributed_orchestrator import DistributedEvaluationOrchestrator
from .distributed.performance_monitor import MultiGPUPerformanceMonitor

# Phase 4: Optimization Engine
from .optimization.strategy_selector import StrategySelector
from .optimization.performance_predictor import PerformancePredictor
from .optimization.optimization_controller import OptimizationController
from .optimization.optimization_types import (
    StrategyType, OptimizationGoal, ModelProfile, HardwareProfile, 
    EvaluationProfile, OptimizationSettings, OptimizationMetrics
)

__all__ = [
    # Base interfaces
    "EvaluationEngine",
    "EvaluationRequest",
    "EvaluationResult",
    "EngineCapabilities",
    "EngineType",
    "ResourceRequirements",
    
    # Lightweight Engine
    "LightweightEvaluationEngine",
    
    # Distributed Engine
    "DistributedEvaluationEngine",
    "MockDistributedEngine", 
    "MultiGPUModelLoader",
    "DistributedEvaluationOrchestrator",
    "MultiGPUPerformanceMonitor",
    
    # Optimization Engine
    "StrategySelector",
    "PerformancePredictor", 
    "OptimizationController",
    "StrategyType",
    "OptimizationGoal",
    "ModelProfile",
    "HardwareProfile",
    "EvaluationProfile", 
    "OptimizationSettings",
    "OptimizationMetrics",
]