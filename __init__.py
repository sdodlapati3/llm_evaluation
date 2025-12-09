"""
LLM Evaluation Framework
=========================

A comprehensive, scalable framework for evaluating Large Language Models
across multiple benchmarks and specialized tasks.

Features:
- 61+ Models: Qwen, Llama 3.1/3.2, Mixtral MoE, StarCoder2, Gemma 2, and more
- 26 Datasets: Coding, mathematics, multimodal, genomics, and specialized tasks
- 11 Categories: Coding, math reasoning, biomedical, multimodal, and more
- Real-time Monitoring: GPU utilization, memory usage, throughput tracking
- Clean Architecture: Modular, maintainable, and scalable

Quick Start:
    >>> from llm_evaluation import evaluation, configs, models
    >>> orchestrator = evaluation.EvaluationOrchestrator()
    >>> model_config = configs.get_model_config("qwen3_8b")

For detailed usage, see the README.md or documentation.
"""

__version__ = "1.0.0"
__author__ = "LLM Evaluation Team"

# Lazy imports to avoid heavy dependencies on package import
def __getattr__(name):
    """Lazy import submodules for faster startup."""
    if name == "evaluation":
        from . import evaluation as _evaluation
        return _evaluation
    elif name == "configs":
        from . import configs as _configs
        return _configs
    elif name == "models":
        from . import models as _models
        return _models
    elif name == "engines":
        from . import engines as _engines
        return _engines
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "__version__",
    "evaluation",
    "configs", 
    "models",
    "engines",
]
