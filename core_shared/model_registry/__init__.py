"""
Enhanced model configuration system for hybrid architecture.

DEPRECATED: This module is deprecated and will be removed in v2.0.
============================================================

Use the canonical implementations instead:
    - configs.model_registry.ModelConfig - For model configuration
    - models.registry.ModelRegistry - For model registration and creation

This module provided enhanced model configuration with multi-GPU support
and engine selection capabilities, but these features were not integrated
into the main pipeline.

The canonical model configuration system is in:
    - configs/model_registry.py (ModelConfig dataclass)
    - configs/model_configs.py (MODEL_CONFIGS dictionary)
    - models/registry.py (ModelRegistry class)
"""

import warnings

warnings.warn(
    "core_shared.model_registry is deprecated and will be removed in v2.0. "
    "Use 'configs.model_registry' for ModelConfig and 'models.registry' for ModelRegistry instead.",
    DeprecationWarning,
    stacklevel=2
)

from .enhanced_model_config import EnhancedModelConfig, ModelSizeCategory
from .model_registry_enhanced import EnhancedModelRegistry

__all__ = [
    'EnhancedModelConfig',
    'ModelSizeCategory', 
    'EnhancedModelRegistry'
]