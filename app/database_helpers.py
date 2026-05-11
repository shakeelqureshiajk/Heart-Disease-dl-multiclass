"""Database helpers for the Streamlit heart disease app."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

from src.hdp.config import DATABASE_URL


@st.cache_resource
def get_db_engine():
    """Get cached database engine."""
    return create_engine(DATABASE_URL, future=True, pool_pre_ping=True)


def ensure_predictions_table(engine) -> None:
    """Create normalized table schema (uses database.py functions)."""
    try:
        from src.hdp.database import create_normalized_tables, save_model_artifacts

        create_normalized_tables()

        models_dir = Path(__file__).resolve().parents[1] / "models"

        for model_type in ["random_forest", "logreg", "ann"]:
            try:
                model_path = models_dir / (f"{model_type}.joblib" if model_type != "ann" else "ann.keras")
                preprocessor_path = models_dir / "preprocessor.joblib"

                if model_path.exists() and preprocessor_path.exists():
                    metrics = {}
                    if (models_dir / "training_report.json").exists():
                        with open(models_dir / "training_report.json", "r") as f:
                            report = json.load(f)
                            prefix = "rf" if model_type == "random_forest" else model_type
                            if f"{prefix}_train" in report:
                                metrics["train"] = report[f"{prefix}_train"]
                            if f"{prefix}_test_auc" in report:
                                metrics["test_auc"] = report[f"{prefix}_test_auc"]

                    save_model_artifacts(
                        model_type=model_type,
                        preprocessor_path=str(preprocessor_path),
                        model_path=str(model_path),
                        metrics=metrics,
                        description=f"{model_type} model trained on UCI heart disease dataset",
                    )
            except Exception:
                pass

    except Exception as e:
        st.warning(f"Could not initialize normalized tables: {e}")


def save_prediction(engine, row: Dict[str, Any]) -> None:
    """Save prediction to normalized database schema."""
    try:
        from src.hdp.database import save_prediction as db_save_prediction

        payload = json.dumps(row["inputs"], default=str)
        success = db_save_prediction(
            timestamp=row["timestamp"],
            model=row["model"],
            risk=row["risk"],
            probability=row["probability"],
            inputs_json=payload,
        )
        if success:
            st.success("Prediction saved to database")
        else:
            st.warning("[WARNING] Could not save to database, will use CSV fallback")
    except Exception as e:
        st.warning(f"Database save failed: {e}")


def fetch_recent_predictions(engine, limit: int = 50) -> pd.DataFrame:
    """Fetch recent predictions from normalized database schema."""
    try:
        from src.hdp.database import get_predictions_df

        df = get_predictions_df(limit=limit)
        if df is None or df.empty:
            return pd.DataFrame(columns=["timestamp", "model", "risk", "probability"])

        rename_map = {
            "created_at": "timestamp",
            "risk_band": "risk",
        }
        df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

        for col in ["timestamp", "model", "risk", "probability"]:
            if col not in df.columns:
                df[col] = None

        df["timestamp"] = pd.to_datetime(df["timestamp"])
        return df[
            ["timestamp", "model", "risk", "probability"]
            + [c for c in df.columns if c not in {"timestamp", "model", "risk", "probability"}]
        ]
    except Exception as e:
        st.warning(f"Could not fetch from database: {e}")
        return pd.DataFrame()
