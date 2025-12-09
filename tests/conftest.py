"""
Pytest fixtures for LLM evaluation tests.

This module provides shared fixtures, mock objects, and test utilities
used across the test suite. By centralizing fixtures here, we:

1. Eliminate the need for sys.path.append in individual test files
2. Provide consistent mock objects across tests
3. Enable proper test isolation and cleanup
4. Support both unit and integration testing scenarios

Usage:
    # In any test file, fixtures are automatically available
    def test_something(sample_model_config, mock_model):
        assert sample_model_config["model_name"] == "test_model"
        assert mock_model.is_loaded
"""

import pytest
import sys
import os
from pathlib import Path
from unittest.mock import MagicMock, patch
from typing import Dict, Any, List, Optional
import tempfile
import json

# ============================================================================
# Path Setup - Ensure project root is in path for all tests
# ============================================================================

PROJECT_ROOT = Path(__file__).parent.parent.absolute()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Set environment variable for tests
os.environ.setdefault("LLM_EVAL_TEST_MODE", "1")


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
        "torch_dtype": "auto",
        "priority": "HIGH",
        "agent_optimized": True,
        "specialization_category": "general",
        "primary_use_cases": ["general"],
    }


@pytest.fixture
def sample_qwen_config() -> Dict[str, Any]:
    """Provide a Qwen model configuration for testing."""
    return {
        "model_name": "qwen3_8b",
        "huggingface_id": "Qwen/Qwen2.5-7B-Instruct",
        "license": "Apache-2.0",
        "size_gb": 15.0,
        "context_window": 131072,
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
        "metadata_path": None,
        "sample_count": 100,
        "evaluation_type": "code_execution",
        "description": "Test dataset for unit tests",
        "implemented": True,
    }


@pytest.fixture
def sample_humaneval_config() -> Dict[str, Any]:
    """Provide a HumanEval-like dataset configuration."""
    return {
        "name": "humaneval",
        "task_type": "coding",
        "data_path": "coding/humaneval.json",
        "sample_count": 164,
        "evaluation_type": "code_execution",
        "description": "Python code generation benchmark",
        "implemented": True,
    }


@pytest.fixture
def evaluation_params() -> Dict[str, Any]:
    """Provide sample evaluation parameters."""
    return {
        "samples": 5,
        "preset": "balanced",
        "continue_on_error": True,
        "save_results": False,
        "dry_run": False,
    }


# ============================================================================
# Mock Fixtures
# ============================================================================

@pytest.fixture
def mock_torch_cuda():
    """Mock torch.cuda for testing without GPU."""
    with patch("torch.cuda.is_available", return_value=False):
        with patch("torch.cuda.device_count", return_value=0):
            with patch("torch.cuda.memory_allocated", return_value=0):
                yield


@pytest.fixture
def mock_torch_cuda_available():
    """Mock torch.cuda as available for testing GPU code paths."""
    with patch("torch.cuda.is_available", return_value=True):
        with patch("torch.cuda.device_count", return_value=1):
            with patch("torch.cuda.memory_allocated", return_value=8 * 1024**3):
                with patch("torch.cuda.get_device_properties") as mock_props:
                    mock_props.return_value.total_memory = 80 * 1024**3
                    mock_props.return_value.name = "NVIDIA H100"
                    yield


@pytest.fixture
def mock_model() -> MagicMock:
    """Provide a mock model object."""
    mock = MagicMock()
    mock.is_loaded = True
    mock.model_name = "test_model"
    mock.generate_response.return_value = "Test response"
    mock.get_memory_usage.return_value = {"gpu_memory_gb": 8.0, "cpu_memory_gb": 2.0}
    mock.unload_model.return_value = None
    return mock


@pytest.fixture
def mock_tokenizer() -> MagicMock:
    """Provide a mock tokenizer."""
    mock = MagicMock()
    mock.encode.return_value = [1, 2, 3, 4, 5]
    mock.decode.return_value = "Test decoded text"
    mock.pad_token_id = 0
    mock.eos_token_id = 2
    return mock


@pytest.fixture
def mock_dataset_manager() -> MagicMock:
    """Provide a mock dataset manager."""
    mock = MagicMock()
    mock.get_available_datasets.return_value = ["humaneval", "mbpp", "gsm8k", "arc_challenge"]
    mock.load_dataset.return_value = [
        {"prompt": "Write a function to add two numbers", "expected": "def add(a, b): return a + b"},
        {"prompt": "Write a function to multiply two numbers", "expected": "def multiply(a, b): return a * b"},
    ]
    mock.validate_dataset.return_value = True
    mock.get_dataset_info.return_value = MagicMock(
        name="humaneval",
        task_type="coding",
        sample_count=164,
        implemented=True,
    )
    return mock


@pytest.fixture
def mock_model_registry() -> MagicMock:
    """Provide a mock model registry."""
    mock = MagicMock()
    mock.get_available_models.return_value = ["qwen3_8b", "qwen3_14b", "llama31_8b"]
    mock.create_model.return_value = MagicMock(is_loaded=True)
    return mock


@pytest.fixture  
def mock_performance_monitor() -> MagicMock:
    """Provide a mock performance monitor."""
    mock = MagicMock()
    mock.start_monitoring.return_value = None
    mock.stop_monitoring.return_value = None
    mock.get_metrics.return_value = {
        "gpu_utilization": 75.0,
        "gpu_memory_used_gb": 60.0,
        "tokens_per_second": 100.0,
    }
    return mock


# ============================================================================
# Path and Directory Fixtures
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


@pytest.fixture
def test_cache_dir(tmp_path) -> Path:
    """Create a temporary cache directory."""
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    return cache_dir


@pytest.fixture
def sample_dataset_file(test_data_dir) -> Path:
    """Create a sample dataset file for testing."""
    dataset_path = test_data_dir / "coding" 
    dataset_path.mkdir(parents=True, exist_ok=True)
    
    sample_data = [
        {
            "task_id": "test_1",
            "prompt": "Write a function to add two numbers",
            "canonical_solution": "def add(a, b):\n    return a + b",
            "test": "assert add(1, 2) == 3",
            "entry_point": "add",
        },
        {
            "task_id": "test_2", 
            "prompt": "Write a function to multiply two numbers",
            "canonical_solution": "def multiply(a, b):\n    return a * b",
            "test": "assert multiply(2, 3) == 6",
            "entry_point": "multiply",
        },
    ]
    
    file_path = dataset_path / "test_dataset.json"
    with open(file_path, "w") as f:
        json.dump(sample_data, f)
    
    return file_path


# ============================================================================
# Evaluation Fixtures
# ============================================================================

@pytest.fixture
def sample_evaluation_result() -> Dict[str, Any]:
    """Provide a sample evaluation result."""
    return {
        "model_name": "test_model",
        "dataset": "humaneval",
        "metrics": {
            "accuracy": 0.85,
            "pass_at_1": 0.75,
            "pass_at_5": 0.90,
        },
        "samples_evaluated": 100,
        "total_time_seconds": 120.5,
        "errors": [],
    }


@pytest.fixture
def sample_predictions() -> List[Dict[str, Any]]:
    """Provide sample model predictions for metric calculation."""
    return [
        {"prediction": "def add(a, b): return a + b", "reference": "def add(a, b): return a + b", "passed": True},
        {"prediction": "def sub(a, b): return a - b", "reference": "def subtract(a, b): return a - b", "passed": False},
        {"prediction": "def mul(a, b): return a * b", "reference": "def multiply(a, b): return a * b", "passed": True},
    ]


# ============================================================================
# Skip Markers and Conditions
# ============================================================================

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


def _check_transformers_available() -> bool:
    """Check if transformers is available."""
    try:
        import transformers
        return True
    except ImportError:
        return False


# Pytest markers for conditional test skipping
requires_gpu = pytest.mark.skipif(
    not _check_gpu_available(),
    reason="Test requires GPU"
)

requires_vllm = pytest.mark.skipif(
    not _check_vllm_available(),
    reason="Test requires vLLM"
)

requires_transformers = pytest.mark.skipif(
    not _check_transformers_available(),
    reason="Test requires transformers"
)

slow_test = pytest.mark.slow


# ============================================================================
# Cleanup Fixtures
# ============================================================================

@pytest.fixture(autouse=True)
def cleanup_cuda():
    """Automatically clean up CUDA memory after each test."""
    yield
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass


@pytest.fixture
def isolated_imports():
    """Provide isolated import context for testing import behavior."""
    # Store original sys.path
    original_path = sys.path.copy()
    original_modules = sys.modules.copy()
    
    yield
    
    # Restore original state
    sys.path = original_path
    # Remove any newly imported modules
    for key in list(sys.modules.keys()):
        if key not in original_modules:
            del sys.modules[key]


# ============================================================================
# Factory Fixtures
# ============================================================================

@pytest.fixture
def create_model_config():
    """Factory fixture to create model configs with custom parameters."""
    def _create(
        model_name: str = "test_model",
        size_gb: float = 8.0,
        preset: str = "balanced",
        **kwargs
    ) -> Dict[str, Any]:
        config = {
            "model_name": model_name,
            "huggingface_id": f"test/{model_name}",
            "license": "Apache-2.0",
            "size_gb": size_gb,
            "context_window": 32768,
            "preset": preset,
            "quantization_method": "none",
            "max_model_len": 32768,
            "gpu_memory_utilization": 0.85,
            "trust_remote_code": True,
        }
        config.update(kwargs)
        return config
    return _create


@pytest.fixture
def create_dataset_config():
    """Factory fixture to create dataset configs with custom parameters."""
    def _create(
        name: str = "test_dataset",
        task_type: str = "coding",
        sample_count: int = 100,
        **kwargs
    ) -> Dict[str, Any]:
        config = {
            "name": name,
            "task_type": task_type,
            "data_path": f"{task_type}/{name}.json",
            "sample_count": sample_count,
            "evaluation_type": "code_execution",
            "description": f"Test {name} dataset",
            "implemented": True,
        }
        config.update(kwargs)
        return config
    return _create
