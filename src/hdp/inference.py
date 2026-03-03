from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import logging

from .preprocess import map_columns
from .preprocess import band_risk

# Configure logging
logger = logging.getLogger(__name__)

# Import TensorFlow once at module level to avoid repeated slow imports
try:
    from tensorflow import keras
    _KERAS_AVAILABLE = True
except ImportError:
    _KERAS_AVAILABLE = False


@dataclass
class InferenceArtifacts:
    preprocessor: Any
    model: Any


def load_artifacts(model_dir: str | None = None, model_name: str = "random_forest", use_db: bool = True) -> InferenceArtifacts:
    """
    Load model artifacts from database or disk.
    
    Args:
        model_dir: Directory to load models from (if use_db=False)
        model_name: Model type (random_forest, logreg, ann)
        use_db: If True, load from database; if False, load from disk
        
    Returns:
        InferenceArtifacts: Preprocessor and model objects
    """
    if use_db:
        # Load from database
        try:
            from .database import get_engine
            from sqlalchemy import text
            
            engine = get_engine()
            
            # Query for latest model artifact
            query = text("""
            SELECT preprocessor_path, model_path FROM model_artifacts
            WHERE model_type = :model_type
            ORDER BY version DESC LIMIT 1
            """)
            
            with engine.connect() as conn:
                result = conn.execute(query, {"model_type": model_name}).fetchone()
            
            if not result:
                logger.warning(f"No model found in database for {model_name}, falling back to disk")
                use_db = False
            else:
                pre_path, model_path = result
                logger.info(f"[SUCCESS] Loading from database: {model_name} (v{result})")
                pre = joblib.load(pre_path)
                
                if model_name == "ann" and not _KERAS_AVAILABLE:
                    raise ImportError("TensorFlow/Keras not installed")
                
                if model_name == "ann":
                    model = keras.models.load_model(model_path)
                else:
                    model = joblib.load(model_path)
                
                return InferenceArtifacts(pre, model)
        except Exception as e:
            logger.warning(f"Failed to load from database: {e}. Falling back to disk.")
            use_db = False
    
    # Load from disk (fallback or if use_db=False)
    p = Path(model_dir) if model_dir else Path(__file__).resolve().parents[2] / "models"
    pre = joblib.load(p / "preprocessor.joblib")
    
    if model_name == "logreg":
        model = joblib.load(p / "logreg.joblib")
    elif model_name == "random_forest":
        model = joblib.load(p / "random_forest.joblib")
    elif model_name == "ann":
        if not _KERAS_AVAILABLE:
            raise ImportError("TensorFlow/Keras not installed. Install with: pip install tensorflow")
        model = keras.models.load_model(p / "ann.keras")
    else:
        raise ValueError("Unknown model name")
    
    return InferenceArtifacts(pre, model)


def _map_class_to_risk_label(class_value: Any) -> str:
    # Expected mapping if model trained on 3-class numeric codes: 0,1,2
    mapping = {0: "Low", 1: "Medium", 2: "High", "0": "Low", "1": "Medium", "2": "High"}
    return mapping.get(class_value, str(class_value))


def predict_one(input_row: Dict[str, Any], artifacts: InferenceArtifacts) -> Dict[str, Any]:
    # Convert None values to NaN for proper handling by imputer
    df = pd.DataFrame([input_row])
    df = df.replace({None: np.nan})
    df = map_columns(df)
    X = artifacts.preprocessor.transform(df)

    # Support binary and multiclass models
    if hasattr(artifacts.model, "predict_proba"):
        proba_all = artifacts.model.predict_proba(X)
        # Shape: (1, n_classes)
        if proba_all.ndim == 2 and proba_all.shape[1] > 2:
            n_classes = proba_all.shape[1]
            classes: List[Any] = getattr(artifacts.model, "classes_", list(range(n_classes)))
            # Build risk probability mapping if 3-class 0/1/2
            risk_probas: Dict[str, float] = {}
            for cls_idx, cls_val in enumerate(classes):
                label = _map_class_to_risk_label(cls_val)
                risk_probas[label] = float(proba_all[0, cls_idx])
            # Pick top class
            best_label = max(risk_probas.items(), key=lambda kv: kv[1])[0]
            return {
                "risk": best_label,
                "probability": risk_probas.get(best_label, 0.0),
                "probas": risk_probas,
            }
        else:
            # Binary case: use positive class probability (assume class 1 is disease)
            proba = float(proba_all[:, 1][0])
    else:
        # Keras model - always call predict() which handles both binary and multiclass
        pred = artifacts.model.predict(X, verbose=0)
        
        # Check shape to determine if multiclass or binary
        if isinstance(pred, np.ndarray):
            # Flatten if needed for consistent handling
            if pred.ndim == 2 and pred.shape[1] > 2:
                # Multiclass output: shape (1, n_classes)
                probas_raw = pred[0]
                risk_probas: Dict[str, float] = {}
                # Assume 3 outputs map to Low, Medium, High
                for idx, label in enumerate(["Low", "Medium", "High"]):
                    if idx < len(probas_raw):
                        risk_probas[label] = float(probas_raw[idx])
                if risk_probas:
                    best_label = max(risk_probas.items(), key=lambda kv: kv[1])[0]
                    return {
                        "risk": best_label,
                        "probability": risk_probas.get(best_label, 0.0),
                        "probas": risk_probas,
                    }
            # If not multiclass, treat as binary probability
            proba = float(pred.flatten()[0])
        else:
            proba = float(pred)

    # Fallback: band binary probability to Low/Medium/High
    risk_band = band_risk(proba)
    return {
        "probability": float(proba),
        "risk": risk_band,
    }
