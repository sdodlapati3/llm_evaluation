# LLM Evaluation Framework: Architecture Consolidation Plan

**Document Version**: 1.0  
**Created**: December 9, 2025  
**Author**: Architecture Review  
**Status**: Implementation In Progress

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Current State Analysis](#2-current-state-analysis)
3. [Target Architecture](#3-target-architecture)
4. [Implementation Phases](#4-implementation-phases)
5. [Detailed Implementation Tasks](#5-detailed-implementation-tasks)
6. [Migration Strategy](#6-migration-strategy)
7. [Testing Strategy](#7-testing-strategy)
8. [Rollback Plan](#8-rollback-plan)
9. [Success Metrics](#9-success-metrics)

---

## 1. Executive Summary

### 1.1 Problem Statement

The llm_evaluation framework has accumulated significant architectural debt through iterative development:

| Issue | Severity | Impact |
|-------|----------|--------|
| 3 duplicate Orchestrator implementations | Critical | Developer confusion, maintenance burden |
| 4 separate ModelRegistry/Config systems | Critical | No single source of truth |
| 20+ sys.path.append hacks | High | Import failures, test issues |
| Unused core_shared/ abstractions | Medium | Cognitive overhead, dead code |
| No proper Python packaging | High | Installation issues, import problems |

### 1.2 Goals

1. **Single Source of Truth**: One orchestrator, one model registry, one config system
2. **Proper Python Package**: Installable with `pip install -e .`
3. **Clean Imports**: Zero `sys.path.append` in production code
4. **Backward Compatibility**: All existing CLI commands continue to work
5. **Test Coverage**: Comprehensive tests for critical paths

### 1.3 Non-Goals (Out of Scope)

- Adding new features (models, datasets, metrics)
- Changing evaluation algorithms
- Modifying CLI argument interfaces
- Restructuring the dataset storage format

---

## 2. Current State Analysis

### 2.1 Duplicate Orchestrators

```
CURRENT STATE:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   evaluation/orchestrator.py                                    │
│   └── EvaluationOrchestrator (USED by run_evaluation.py)        │
│       - Manages evaluation workflows                            │
│       - Handles result aggregation                              │
│       - 449 lines                                               │
│                                                                 │
│   core_shared/orchestration/evaluation_orchestrator.py          │
│   └── EvaluationOrchestrator (UNUSED)                           │
│       - Hybrid engine routing concept                           │
│       - More sophisticated but not integrated                   │
│       - 538 lines                                               │
│                                                                 │
│   engines/distributed/distributed_orchestrator.py               │
│   └── DistributedEvaluationOrchestrator                         │
│       - Multi-GPU specific coordination                         │
│       - Used by DistributedEvaluationEngine                     │
│       - 600+ lines                                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Duplicate Model Registries

```
CURRENT STATE:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   models/registry.py                                            │
│   └── ModelRegistry                                             │
│       - Simple dictionary-based registration                    │
│       - create_generic_model() function                         │
│       - USED by evaluation pipeline                             │
│                                                                 │
│   configs/model_registry.py                                     │
│   └── ModelConfig dataclass                                     │
│   └── MODEL_CONFIGS dictionary                                  │
│       - 1424 lines of model definitions                         │
│       - THE canonical model definitions                         │
│                                                                 │
│   configs/model_configs.py                                      │
│   └── Re-exports from model_registry, preset_configs, etc.      │
│       - Facade pattern (undocumented)                           │
│       - Backward compatibility layer                            │
│                                                                 │
│   core_shared/model_registry/                                   │
│   └── EnhancedModelConfig (UNUSED)                              │
│   └── EnhancedModelRegistry (UNUSED)                            │
│       - Multi-GPU config fields                                 │
│       - Engine selection logic                                  │
│       - Never integrated                                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.3 Import Path Issues

Files with `sys.path.append`:
- `evaluation/run_evaluation.py` (duplicated append!)
- `category_evaluation.py`
- `manage_datasets.py`
- `test_auth_fix.py`
- `tests/test_new_qwen_models.py` (hardcoded absolute path!)
- `tests/test_category_mapping.py`
- `tests/test_foundation.py`
- `tests/test_aot_with_real_model.py`
- `tests/test_aot_implementation.py`
- `tests/test_working_models.py`
- `tests/integration/hybrid_integration_adapter.py`
- `scripts/test_h100_compatibility.py` (3 times!)
- Multiple archive scripts

### 2.4 Unused Code in core_shared/

```
core_shared/
├── interfaces/
│   └── evaluation_interfaces.py    # Defines EvaluationEngine ABC
│       - EvaluationRequest         # Used by engines/
│       - EvaluationResult          # Used by engines/
│       - EngineRegistry            # UNUSED
│       - EngineCapabilities        # Used
│
├── model_registry/
│   ├── enhanced_model_config.py    # UNUSED - good ideas, not integrated
│   └── model_registry_enhanced.py  # UNUSED
│
└── orchestration/
    └── evaluation_orchestrator.py  # UNUSED - conflicts with evaluation/
```

---

## 3. Target Architecture

### 3.1 Simplified Structure

```
TARGET STATE:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   llm_evaluation/                                               │
│   ├── __init__.py              # Package initialization         │
│   ├── pyproject.toml           # Package configuration          │
│   │                                                             │
│   ├── configs/                                                  │
│   │   ├── __init__.py          # Exports MODEL_CONFIGS, etc.    │
│   │   ├── model_registry.py    # CANONICAL ModelConfig + configs│
│   │   ├── preset_configs.py    # Preset variations              │
│   │   ├── scientific_configs.py                                 │
│   │   └── config_validation.py # Validation utilities           │
│   │                                                             │
│   ├── models/                                                   │
│   │   ├── __init__.py          # Exports ModelRegistry          │
│   │   ├── registry.py          # CANONICAL ModelRegistry        │
│   │   ├── base_model.py        # Base implementation            │
│   │   └── qwen_implementation.py                                │
│   │                                                             │
│   ├── evaluation/                                               │
│   │   ├── __init__.py          # Exports key components         │
│   │   ├── orchestrator.py      # CANONICAL Orchestrator         │
│   │   ├── dataset_manager.py   # Dataset management             │
│   │   ├── evaluation_engine.py # Core evaluation logic          │
│   │   ├── metrics.py           # Evaluation metrics             │
│   │   └── ...                                                   │
│   │                                                             │
│   ├── engines/                                                  │
│   │   ├── __init__.py          # Exports engine classes         │
│   │   ├── base.py              # NEW: Shared engine interfaces  │
│   │   ├── lightweight/         # Single-GPU engine              │
│   │   ├── distributed/         # Multi-GPU engine               │
│   │   └── optimization/        # Strategy selection             │
│   │                                                             │
│   └── tests/                                                    │
│       ├── conftest.py          # NEW: Pytest fixtures           │
│       ├── unit/                # NEW: Unit tests                │
│       └── integration/         # Integration tests              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 Dependency Flow

```
                    ┌─────────────────┐
                    │  CLI Entry      │
                    │  Points         │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  evaluation/    │
                    │  orchestrator   │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ models/  │  │evaluation│  │ engines/ │
        │ registry │  │dataset_  │  │          │
        │          │  │manager   │  │          │
        └────┬─────┘  └──────────┘  └────┬─────┘
             │                           │
             ▼                           ▼
        ┌──────────┐              ┌──────────────┐
        │ configs/ │              │engines/base  │
        │model_    │              │(interfaces)  │
        │registry  │              └──────────────┘
        └──────────┘
```

### 3.3 Key Decisions

| Decision | Rationale |
|----------|-----------|
| Keep `evaluation/orchestrator.py` as canonical | It's the one actually in use |
| Deprecate `core_shared/orchestration/` | Unused, would require major refactoring to integrate |
| Keep `core_shared/interfaces/` | Actually used by engines/ |
| Delete `core_shared/model_registry/` | Unused, duplicates configs/ |
| Create `engines/base.py` | Extract shared interfaces currently in core_shared |
| Create `pyproject.toml` | Modern Python packaging standard |
| Create `tests/conftest.py` | Pytest fixtures for shared test utilities |

---

## 4. Implementation Phases

### Phase 1: Foundation (This Session)
**Duration**: Immediate  
**Risk**: Low  

1. Create `pyproject.toml` for proper packaging
2. Create package `__init__.py` files with proper exports
3. Create `tests/conftest.py` with fixtures
4. Create `engines/base.py` with extracted interfaces

### Phase 2: Import Cleanup (This Session)
**Duration**: Immediate  
**Risk**: Medium  

1. Remove all `sys.path.append` from production code
2. Update relative/absolute imports to use package structure
3. Fix the duplicate import line in `run_evaluation.py`
4. Standardize try/except ImportError patterns

### Phase 3: Consolidation (This Session)
**Duration**: Immediate  
**Risk**: Medium  

1. Mark `core_shared/model_registry/` as deprecated
2. Mark `core_shared/orchestration/` as deprecated
3. Update documentation to reflect canonical locations
4. Add deprecation warnings where needed

### Phase 4: Validation (This Session)
**Duration**: Immediate  
**Risk**: Low  

1. Verify all CLI entry points work
2. Run existing tests
3. Verify import paths resolve correctly

---

## 5. Detailed Implementation Tasks

### 5.1 Create pyproject.toml

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "llm-evaluation"
version = "1.0.0"
description = "Comprehensive LLM evaluation framework"
requires-python = ">=3.10"
dependencies = [
    "torch>=2.4.0",
    "transformers>=4.44.0",
    "vllm>=0.6.0",
    # ... (from requirements.txt)
]

[project.scripts]
llm-eval = "evaluation.run_evaluation:main"
category-eval = "category_evaluation:main"
show-datasets = "show_datasets:main"
show-models = "show_models:main"

[tool.setuptools.packages.find]
where = ["."]
include = ["evaluation*", "models*", "configs*", "engines*", "core_shared*"]
```

### 5.2 Create/Update __init__.py Files

#### configs/__init__.py
```python
"""Configuration module for LLM evaluation framework."""
from .model_registry import ModelConfig, MODEL_CONFIGS, get_model_config
from .preset_configs import QWEN_MODEL_CONFIGS, get_preset_variants
from .scientific_configs import SCIENTIFIC_MODEL_CONFIGS
from .config_validation import validate_model_config, estimate_memory_usage

__all__ = [
    "ModelConfig",
    "MODEL_CONFIGS", 
    "get_model_config",
    "QWEN_MODEL_CONFIGS",
    "get_preset_variants",
    "SCIENTIFIC_MODEL_CONFIGS",
    "validate_model_config",
    "estimate_memory_usage",
]
```

#### models/__init__.py
```python
"""Model implementations and registry."""
from .registry import ModelRegistry, get_model_registry
from .base_model import BaseModelImplementation

__all__ = [
    "ModelRegistry",
    "get_model_registry", 
    "BaseModelImplementation",
]
```

#### evaluation/__init__.py
```python
"""Core evaluation components."""
from .orchestrator import EvaluationOrchestrator
from .dataset_manager import EnhancedDatasetManager
from .evaluation_engine import EvaluationEngine
from .metrics import EvaluationMetrics

__all__ = [
    "EvaluationOrchestrator",
    "EnhancedDatasetManager",
    "EvaluationEngine",
    "EvaluationMetrics",
]
```

### 5.3 Create engines/base.py

Extract shared interfaces from `core_shared/interfaces/evaluation_interfaces.py`:

```python
"""
Base interfaces for evaluation engines.

This module provides the abstract base classes and shared data structures
used by both lightweight and distributed evaluation engines.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Any, Optional
import time


class EngineType(Enum):
    """Types of evaluation engines available."""
    LIGHTWEIGHT = "lightweight"
    DISTRIBUTED = "distributed"
    AUTO = "auto"


@dataclass
class ResourceRequirements:
    """Resource requirements for evaluation tasks."""
    gpu_memory_gb: float = 0.0
    cpu_cores: int = 1
    system_memory_gb: float = 8.0
    tensor_parallel_size: int = 1
    pipeline_parallel_size: int = 1
    min_gpu_count: int = 1


@dataclass
class EngineCapabilities:
    """Capabilities and constraints of an evaluation engine."""
    engine_type: EngineType
    max_model_size_gb: float
    supports_tensor_parallel: bool = False
    supports_pipeline_parallel: bool = False
    max_gpu_count: int = 1
    supported_dtypes: List[str] = field(default_factory=lambda: ["float16", "bfloat16"])


@dataclass
class EvaluationRequest:
    """Request for model evaluation."""
    request_id: str
    model_config: Any
    datasets: List[str]
    evaluation_params: Dict[str, Any]
    resource_constraints: Optional[ResourceRequirements] = None
    submitted_at: float = field(default_factory=time.time)


@dataclass
class EvaluationResult:
    """Result of model evaluation."""
    request_id: str
    model_name: str
    status: str
    metrics: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    completed_at: float = field(default_factory=time.time)


class EvaluationEngine(ABC):
    """Abstract base class for evaluation engines."""
    
    def __init__(self, engine_id: str, capabilities: EngineCapabilities):
        self.engine_id = engine_id
        self.capabilities = capabilities
        self._is_initialized = False
    
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the engine."""
        pass
    
    @abstractmethod
    def can_handle(self, request: EvaluationRequest) -> bool:
        """Check if this engine can handle the request."""
        pass
    
    @abstractmethod
    def evaluate(self, request: EvaluationRequest) -> EvaluationResult:
        """Execute evaluation."""
        pass
    
    @abstractmethod
    def shutdown(self) -> bool:
        """Shutdown the engine."""
        pass
```

### 5.4 Create tests/conftest.py

```python
"""
Pytest fixtures for LLM evaluation tests.

This module provides shared fixtures, mock objects, and test utilities
used across the test suite.
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch
from typing import Dict, Any

# Ensure the project root is in the path for test imports
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================================
# Configuration Fixtures
# ============================================================================

@pytest.fixture
def sample_model_config() -> Dict[str, Any]:
    """Provide a sample model configuration for testing."""
    return {
        "model_name": "test_model",
        "huggingface_id": "test/test-model",
        "license": "Apache-2.0",
        "size_gb": 8.0,
        "context_window": 32768,
        "preset": "balanced",
        "quantization_method": "none",
        "max_model_len": 32768,
        "gpu_memory_utilization": 0.85,
        "trust_remote_code": True,
    }


@pytest.fixture
def sample_dataset_config() -> Dict[str, Any]:
    """Provide a sample dataset configuration for testing."""
    return {
        "name": "test_dataset",
        "task_type": "coding",
        "data_path": "coding/test.json",
        "sample_count": 100,
        "evaluation_type": "code_execution",
        "description": "Test dataset",
    }


# ============================================================================
# Mock Fixtures
# ============================================================================

@pytest.fixture
def mock_torch_cuda():
    """Mock torch.cuda for testing without GPU."""
    with patch("torch.cuda.is_available", return_value=False):
        with patch("torch.cuda.device_count", return_value=0):
            yield


@pytest.fixture
def mock_model():
    """Provide a mock model object."""
    mock = MagicMock()
    mock.is_loaded = True
    mock.model_name = "test_model"
    mock.generate_response.return_value = "Test response"
    return mock


@pytest.fixture
def mock_dataset_manager():
    """Provide a mock dataset manager."""
    mock = MagicMock()
    mock.get_available_datasets.return_value = ["humaneval", "mbpp", "gsm8k"]
    mock.load_dataset.return_value = [
        {"prompt": "Test prompt 1", "expected": "Expected 1"},
        {"prompt": "Test prompt 2", "expected": "Expected 2"},
    ]
    return mock


# ============================================================================
# Path Fixtures
# ============================================================================

@pytest.fixture
def project_root() -> Path:
    """Return the project root path."""
    return PROJECT_ROOT


@pytest.fixture
def test_data_dir(tmp_path) -> Path:
    """Create a temporary directory for test data."""
    data_dir = tmp_path / "test_data"
    data_dir.mkdir()
    return data_dir


@pytest.fixture
def test_results_dir(tmp_path) -> Path:
    """Create a temporary directory for test results."""
    results_dir = tmp_path / "results"
    results_dir.mkdir()
    return results_dir


# ============================================================================
# Evaluation Fixtures
# ============================================================================

@pytest.fixture
def evaluation_params() -> Dict[str, Any]:
    """Provide sample evaluation parameters."""
    return {
        "samples": 5,
        "preset": "balanced",
        "continue_on_error": True,
        "save_results": False,
    }


# ============================================================================
# Skip Conditions
# ============================================================================

requires_gpu = pytest.mark.skipif(
    not _check_gpu_available(),
    reason="Test requires GPU"
)

requires_vllm = pytest.mark.skipif(
    not _check_vllm_available(),
    reason="Test requires vLLM"
)


def _check_gpu_available() -> bool:
    """Check if GPU is available."""
    try:
        import torch
        return torch.cuda.is_available()
    except ImportError:
        return False


def _check_vllm_available() -> bool:
    """Check if vLLM is available."""
    try:
        import vllm
        return True
    except ImportError:
        return False
```

### 5.5 Files to Modify for Import Cleanup

| File | Changes |
|------|---------|
| `evaluation/run_evaluation.py` | Remove duplicate sys.path.append, clean imports |
| `category_evaluation.py` | Remove sys.path.append, use package imports |
| `manage_datasets.py` | Remove sys.path.append |
| `show_datasets.py` | Ensure proper imports |
| `show_models.py` | Ensure proper imports |
| `tests/test_*.py` | Remove sys.path manipulation, use conftest |

### 5.6 Deprecation Notices

Add to `core_shared/model_registry/__init__.py`:
```python
"""
DEPRECATED: This module is deprecated and will be removed in v2.0.

Use the canonical implementations instead:
- configs.model_registry.ModelConfig
- models.registry.ModelRegistry

This module exists only for backward compatibility.
"""
import warnings
warnings.warn(
    "core_shared.model_registry is deprecated. "
    "Use configs.model_registry and models.registry instead.",
    DeprecationWarning,
    stacklevel=2
)
```

Add to `core_shared/orchestration/__init__.py`:
```python
"""
DEPRECATED: This module is deprecated and will be removed in v2.0.

Use the canonical implementation instead:
- evaluation.orchestrator.EvaluationOrchestrator

This module exists only for backward compatibility.
"""
import warnings
warnings.warn(
    "core_shared.orchestration is deprecated. "
    "Use evaluation.orchestrator instead.",
    DeprecationWarning,
    stacklevel=2
)
```

---

## 6. Migration Strategy

### 6.1 Backward Compatibility Guarantees

All existing usage patterns will continue to work:

```python
# These will all continue to work:
from configs.model_configs import MODEL_CONFIGS, ModelConfig
from evaluation.orchestrator import EvaluationOrchestrator
from models.registry import ModelRegistry

# CLI commands unchanged:
python evaluation/run_evaluation.py --model qwen3_8b --dataset humaneval
python category_evaluation.py --category coding_specialists --samples 5
```

### 6.2 New Recommended Patterns

After installation with `pip install -e .`:

```python
# Package-level imports (preferred):
from llm_evaluation.configs import MODEL_CONFIGS, ModelConfig
from llm_evaluation.evaluation import EvaluationOrchestrator
from llm_evaluation.models import ModelRegistry

# Or use the package directly:
import llm_evaluation
orchestrator = llm_evaluation.evaluation.EvaluationOrchestrator()
```

---

## 7. Testing Strategy

### 7.1 Pre-Implementation Tests

Before making changes, verify current state:

```bash
# Test current CLI works
python evaluation/run_evaluation.py --help
python category_evaluation.py --dry-run --category coding_specialists
python show_datasets.py
python show_models.py

# Test current imports work
python -c "from configs.model_configs import MODEL_CONFIGS; print(len(MODEL_CONFIGS))"
python -c "from evaluation.orchestrator import EvaluationOrchestrator; print('OK')"
```

### 7.2 Post-Implementation Tests

After changes, verify:

```bash
# Install in editable mode
pip install -e .

# Test package imports
python -c "from llm_evaluation.configs import MODEL_CONFIGS; print(len(MODEL_CONFIGS))"
python -c "from llm_evaluation.evaluation import EvaluationOrchestrator; print('OK')"

# Test CLI still works
python evaluation/run_evaluation.py --help
python category_evaluation.py --dry-run --category coding_specialists

# Test entry points (after pip install)
llm-eval --help
category-eval --dry-run --category coding_specialists

# Run pytest
pytest tests/ -v
```

### 7.3 Test Coverage Targets

| Component | Current | Target |
|-----------|---------|--------|
| configs/ | Unknown | 70% |
| models/ | Unknown | 60% |
| evaluation/ | Unknown | 50% |
| engines/ | Unknown | 40% |

---

## 8. Rollback Plan

### 8.1 Version Control Strategy

All changes will be committed incrementally:

```bash
# Phase 1: Foundation
git commit -m "Add pyproject.toml and package __init__.py files"

# Phase 2: Imports
git commit -m "Clean up import paths and remove sys.path manipulation"

# Phase 3: Consolidation
git commit -m "Add deprecation warnings for unused modules"

# Phase 4: Tests
git commit -m "Add pytest fixtures and update tests"
```

### 8.2 Rollback Procedure

If issues are discovered:

```bash
# Identify problematic commit
git log --oneline

# Revert specific commit
git revert <commit-hash>

# Or reset to known good state
git reset --hard <known-good-commit>
```

### 8.3 Known Risk Areas

| Risk | Mitigation |
|------|------------|
| Import path changes break scripts | Verify all entry points before committing |
| pyproject.toml incorrect | Test `pip install -e .` immediately |
| Test fixtures break existing tests | Run full test suite before committing |

---

## 9. Success Metrics

### 9.1 Quantitative Metrics

| Metric | Before | After | Target |
|--------|--------|-------|--------|
| sys.path.append count | 20+ | 0 (prod) | 0 in production code |
| Duplicate orchestrators | 3 | 1 canonical | 1 |
| Duplicate registries | 4 | 1 canonical | 1 |
| Package installable | No | Yes | pip install -e . works |
| pytest fixtures | 0 | 10+ | Basic coverage |

### 9.2 Qualitative Metrics

- [ ] New developers can understand the canonical locations
- [ ] IDE "Go to Definition" works correctly
- [ ] No deprecation warnings in normal usage
- [ ] Documentation reflects actual architecture

---

## Appendix A: File Change Summary

### Files to Create

1. `pyproject.toml` - Package configuration
2. `engines/base.py` - Extracted interfaces
3. `tests/conftest.py` - Pytest fixtures

### Files to Modify

1. `llm_evaluation/__init__.py` - Create package root
2. `configs/__init__.py` - Add proper exports
3. `models/__init__.py` - Add proper exports  
4. `evaluation/__init__.py` - Add proper exports
5. `engines/__init__.py` - Update exports
6. `evaluation/run_evaluation.py` - Remove sys.path hacks
7. `category_evaluation.py` - Remove sys.path hacks
8. `manage_datasets.py` - Remove sys.path hacks
9. `tests/test_*.py` - Update imports

### Files to Deprecate (Add Warnings)

1. `core_shared/model_registry/__init__.py`
2. `core_shared/orchestration/__init__.py`

---

## Appendix B: Implementation Checklist

### Phase 1: Foundation
- [ ] Create `pyproject.toml`
- [ ] Create root `__init__.py`
- [ ] Update `configs/__init__.py`
- [ ] Update `models/__init__.py`
- [ ] Update `evaluation/__init__.py`
- [ ] Create `engines/base.py`
- [ ] Create `tests/conftest.py`

### Phase 2: Import Cleanup
- [ ] Fix `evaluation/run_evaluation.py`
- [ ] Fix `category_evaluation.py`
- [ ] Fix `manage_datasets.py`
- [ ] Update test imports

### Phase 3: Consolidation
- [ ] Add deprecation to `core_shared/model_registry/`
- [ ] Add deprecation to `core_shared/orchestration/`
- [ ] Update README.md

### Phase 4: Validation
- [ ] Test `pip install -e .`
- [ ] Test all CLI commands
- [ ] Run pytest suite
- [ ] Verify no regressions

---

*Document End*
