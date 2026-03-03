"""
Shared base classes and utilities for all models
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class TrainedModel:
    """Container for trained model and its metrics"""
    model: Any
    metrics: Dict[str, float]
