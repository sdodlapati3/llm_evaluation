"""
Configuration module for LLM evaluation framework.

This module provides model configurations, presets, and validation utilities
for the LLM evaluation framework.

Canonical Exports:
    - ModelConfig: Dataclass for model configuration
    - MODEL_CONFIGS: Dictionary of all model configurations
    - get_model_config: Function to retrieve model config by name
    - QWEN_MODEL_CONFIGS: Qwen-specific configurations
    - SCIENTIFIC_MODEL_CONFIGS: Scientific/biomedical model configs
    - validate_model_config: Configuration validation utility
    - estimate_memory_usage: Memory estimation utility
"""

# Import from model_registry (canonical ModelConfig and MODEL_CONFIGS)
from .model_registry import (
    ModelConfig,
    MODEL_CONFIGS,
    get_model_config,
    get_all_model_names,
    get_models_by_license,
    get_models_by_priority,
)

# Import from preset_configs
from .preset_configs import (
    QWEN_MODEL_CONFIGS,
    ALL_MODEL_CONFIGS,
    create_qwen3_8b_configs,
    create_qwen3_14b_configs,
    get_all_qwen_variants,
    get_preset_variants,
)

# Import from scientific_configs
from .scientific_configs import (
    SCIENTIFIC_MODEL_CONFIGS,
    get_biomedical_models,
    get_scientific_embedding_models,
    get_all_scientific_models,
    get_models_by_use_case,
)

# Import from config_validation
from .config_validation import (
    validate_model_config,
    estimate_memory_usage,
    get_high_priority_models,
    get_agent_optimized_models,
    get_coding_optimized_models,
    get_mathematical_reasoning_models,
    get_multimodal_models,
    get_efficiency_models,
    get_all_model_configs,
    get_model_by_huggingface_id,
    get_models_by_size_range,
    recommend_config_for_task,
)

__all__ = [
    # Core configuration
    "ModelConfig",
    "MODEL_CONFIGS",
    "get_model_config",
    "get_all_model_names",
    "get_models_by_license",
    "get_models_by_priority",
    
    # Preset configurations
    "QWEN_MODEL_CONFIGS",
    "ALL_MODEL_CONFIGS",
    "create_qwen3_8b_configs",
    "create_qwen3_14b_configs",
    "get_all_qwen_variants",
    "get_preset_variants",
    
    # Scientific configurations
    "SCIENTIFIC_MODEL_CONFIGS",
    "get_biomedical_models",
    "get_scientific_embedding_models",
    "get_all_scientific_models",
    "get_models_by_use_case",
    
    # Validation and utilities
    "validate_model_config",
    "estimate_memory_usage",
    "get_high_priority_models",
    "get_agent_optimized_models",
    "get_coding_optimized_models",
    "get_mathematical_reasoning_models",
    "get_multimodal_models",
    "get_efficiency_models",
    "get_all_model_configs",
    "get_model_by_huggingface_id",
    "get_models_by_size_range",
    "recommend_config_for_task",
]
