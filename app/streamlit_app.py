import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# Ensure project root is on the import path for `src` package
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.hdp.config import DATABASE_URL
from src.hdp.inference import load_artifacts, predict_one

st.set_page_config(page_title="Heart Disease Prediction using DL", layout="wide")

# ---------------------------
# UI Constants and helpers
# ---------------------------
FEATURE_LABELS: Dict[str, str] = {
    "age": "Age (years)",
    "sex": "Sex",
    "cp": "Chest Pain Type",
    "trestbps": "Resting Blood Pressure (mm Hg)",
    "chol": "Serum Cholesterol (mg/dL)",
    "fbs": "Fasting Blood Sugar >120 mg/dL",
    "restecg": "Resting ECG Results",
    "thalach": "Max Heart Rate Achieved",
    "exang": "Exercise Induced Angina",
    "oldpeak": "ST Depression (Exercise)",
    "slope": "ST Segment Slope",
    "ca": "Major Vessels (0-4)",
    "thal": "Thalassemia Status",
}

FEATURE_HELP: Dict[str, str] = {
    "age": "Patient's age in years",
    "sex": "Biological sex of the patient (0=Female, 1=Male)",
    "cp": "Type of chest pain: 1=Typical Angina, 2=Atypical Angina, 3=Non-Anginal Pain, 4=Asymptomatic",
    "trestbps": "Resting blood pressure measured in mm Hg",
    "chol": "Serum cholesterol level in mg/dL",
    "fbs": "Fasting blood sugar > 120 mg/dL (0=No, 1=Yes) - indicates diabetes risk",
    "restecg": "Resting ECG results: 0=Normal, 1=ST-T Abnormality, 2=Left Ventricular Hypertrophy",
    "thalach": "Maximum heart rate achieved during exercise stress test",
    "exang": "Exercise-induced angina (chest pain): 0=No, 1=Yes",
    "oldpeak": "ST depression induced by exercise relative to rest (indicates myocardial ischemia)",
    "slope": "Slope of peak exercise ST segment: 1=Upsloping, 2=Flat, 3=Downsloping",
    "ca": "Number of major coronary vessels (0-4) colored by fluoroscopy",
    "thal": "Thalassemia (blood disorder): 3=Normal, 6=Fixed Defect, 7=Reversible Defect",
}

NUMERIC_RANGES: Dict[str, tuple] = {
    "age": (18, 100),
    "trestbps": (70, 220),
    "chol": (100, 600),
    "thalach": (60, 220),
    "oldpeak": (0.0, 6.5),
    "ca": (0, 4),
}

DEFAULT_VALUES: Dict[str, Any] = {
    "age": 55,
    "sex": 1,
    "cp": 1,
    "trestbps": 130,
    "chol": 245,
    "fbs": 0,
    "restecg": 1,
    "thalach": 120,
    "exang": 0,
    "oldpeak": 0.5,
    "slope": 2,
    "ca": 0,
    "thal": 3,
}

CATEGORICAL_OPTIONS: Dict[str, List[Dict[str, Any]]] = {
    "sex": [
        {"label": "Not Available", "value": None},
        {"label": "Female", "value": 0},
        {"label": "Male", "value": 1},
    ],
    "cp": [
        {"label": "Not Available", "value": None},
        {"label": "Typical Angina", "value": 1},
        {"label": "Atypical Angina", "value": 2},
        {"label": "Non-Anginal Pain", "value": 3},
        {"label": "Asymptomatic", "value": 4},
    ],
    "fbs": [
        {"label": "Not Available", "value": None},
        {"label": "No (≤ 120 mg/dL)", "value": 0},
        {"label": "Yes (> 120 mg/dL)", "value": 1},
    ],
    "restecg": [
        {"label": "Not Available", "value": None},
        {"label": "Normal", "value": 0},
        {"label": "ST-T Wave Abnormality", "value": 1},
        {"label": "Left Ventricular Hypertrophy", "value": 2},
    ],
    "exang": [
        {"label": "Not Available", "value": None},
        {"label": "No", "value": 0},
        {"label": "Yes", "value": 1},
    ],
    "slope": [
        {"label": "Not Available", "value": None},
        {"label": "Upsloping", "value": 1},
        {"label": "Flat", "value": 2},
        {"label": "Downsloping", "value": 3},
    ],
    "thal": [
        {"label": "Not Available", "value": None},
        {"label": "Normal", "value": 3},
        {"label": "Fixed Defect", "value": 6},
        {"label": "Reversible Defect", "value": 7},
    ],
}

RISK_COLORS = {
    "Low": "#2e8b57",    # green
    "Medium": "#e6a100", # amber
    "High": "#c0392b",   # red
}

RISK_STEPS = {
    "Low": "Maintain routine checkups and a heart-healthy lifestyle.",
    "Medium": "Consider lifestyle adjustments and discuss with a clinician.",
    "High": "Consult a clinician promptly and review risk factors in detail.",
}


# ---------------------------
# Database helpers (PostgreSQL-first, fallback-compatible)
# ---------------------------

@st.cache_resource
def get_db_engine():
    return create_engine(DATABASE_URL, future=True, pool_pre_ping=True)


def ensure_predictions_table(engine) -> None:
    """Create normalized table schema (uses database.py functions)."""
    try:
        from src.hdp.database import create_normalized_tables, save_model_artifacts
        create_normalized_tables()
        
        # Ensure model artifacts are registered in database
        models_dir = Path(__file__).resolve().parents[1] / "models"
        import json
        
        for model_type in ["random_forest", "logreg", "ann"]:
            try:
                model_path = models_dir / (f"{model_type}.joblib" if model_type != "ann" else "ann.keras")
                preprocessor_path = models_dir / "preprocessor.joblib"
                
                if model_path.exists() and preprocessor_path.exists():
                    metrics = {}
                    if (models_dir / "training_report.json").exists():
                        with open(models_dir / "training_report.json", "r") as f:
                            report = json.load(f)
                            # Extract metrics for this model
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
                        description=f"{model_type} model trained on UCI heart disease dataset"
                    )
            except Exception as e:
                pass  # Silently skip if artifact save fails (already exists)
                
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
            inputs_json=payload
        )
        if success:
            st.success("[OK] Prediction saved to database")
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

        # Normalize column names regardless of backend
        rename_map = {
            "created_at": "timestamp",
            "risk_band": "risk",
        }
        df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

        # Ensure required columns exist
        for col in ["timestamp", "model", "risk", "probability"]:
            if col not in df.columns:
                df[col] = None

        df["timestamp"] = pd.to_datetime(df["timestamp"])
        return df[["timestamp", "model", "risk", "probability"] + [c for c in df.columns if c not in {"timestamp", "model", "risk", "probability"}]]
    except Exception as e:
        st.warning(f"Could not fetch from database: {e}")
        return pd.DataFrame()


def set_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg: #f5f8fb;
            --card: #ffffff;
            --border: #e5e8ec;
            --text: #1f2a3d;
            --muted: #5f6b7a;
        }
        .main { background: var(--bg); }
        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 12px;
            margin-bottom: 12px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
        }
        .card-title { 
            font-weight: 600; 
            color: var(--text); 
            margin-bottom: 8px; 
            font-size: 1.1em;
        }
        .badge {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 999px;
            color: #fff;
            font-weight: 600;
            letter-spacing: 0.2px;
            font-size: 1.1em;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def risk_badge(risk: str, probability: float) -> str:
    color = RISK_COLORS.get(risk, "#6c757d")
    return f"<span class='badge' style='background:{color}'>{risk} Risk ({probability:.1%} Confidence)</span>"


def build_rationale(inputs: Dict[str, Any]) -> str:
    reasons: List[str] = []
    if inputs.get("chol", 0) > 240:
        reasons.append("elevated cholesterol")
    if inputs.get("trestbps", 0) > 140:
        reasons.append("high resting blood pressure")
    if inputs.get("oldpeak", 0) > 2.0:
        reasons.append("significant ST depression")
    if inputs.get("exang", 0) == 1:
        reasons.append("exercise-induced angina")
    if inputs.get("ca", 0) >= 2:
        reasons.append("multiple major vessels affected")
    if inputs.get("age", 0) > 65:
        reasons.append("age over 65")
    if not reasons:
        return "Based on combined clinical factors."
    return "Key factors: " + ", ".join(reasons[:4]) + "."


def validate_inputs(inputs: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    for feat, (min_v, max_v) in NUMERIC_RANGES.items():
        val = inputs.get(feat)
        if val is None:
            continue
        if val < min_v or val > max_v:
            errors.append(f"{FEATURE_LABELS.get(feat, feat)} should be between {min_v} and {max_v}.")
    return errors


def get_missing_fields(inputs: Dict[str, Any]) -> List[str]:
    """Return list of field labels that have missing values."""
    missing = []
    for feat, val in inputs.items():
        if val is None:
            missing.append(FEATURE_LABELS.get(feat, feat))
    return missing


@st.cache_resource
def get_artifacts(model_name: str):
    return load_artifacts(model_name=model_name)


set_theme()
db_engine = None
try:
    db_engine = get_db_engine()
    ensure_predictions_table(db_engine)
    db_ready = True
except SQLAlchemyError as db_err:
    db_ready = False
    st.warning(f"Database connection issue: {db_err}")

st.title("Heart Disease Prediction using Deep Learning with Multi-Class Classification")


with st.sidebar:
    st.header("Model Selection")
    model_choice = st.selectbox(
        "Choose Model",
        ["random_forest", "logreg", "ann"],
        index=0,
        format_func=lambda x: {
            "random_forest": "Random Forest",
            "logreg": "Logistic Regression",
            "ann": "Neural Network"
        }.get(x, x),
    )
    artifacts = None
    try:
        if model_choice == "ann":
            with st.spinner("Loading Neural Network model (this may take a moment)..."):
                artifacts = get_artifacts(model_choice)
        else:
            artifacts = get_artifacts(model_choice)
    except Exception as e:
        # Extract just the filename from the full path error
        error_str = str(e)
        missing_file = None
        if "No such file or directory" in error_str:
            # Extract filename from path
            parts = error_str.split("'")
            if len(parts) > 1:
                missing_file = Path(parts[1]).name
        
        st.error("Model Files Missing")
        if missing_file:
            st.write(f"Cannot find **{missing_file}** in the `models/` directory.")
        else:
            st.write("Cannot find required model files in the `models/` directory.")
        
        st.info(
            "**Next Steps:**\n\n"
            "1. **Train New Models:** Go to the 'Training' section above\n"
            "2. **Load Existing Models:** Use the training tools to import pre-trained models\n"
            "3. **Check Manually:** Ensure the `models/` folder contains:\n"
            "   - `preprocessor.joblib`\n"
            "   - `logreg.joblib` (or other trained models)\n"
        )
    st.markdown("---")
    st.header("Load Sample Data")
    sample_path = Path("data/raw/heart_sample.csv")
    if st.button("Load Sample Patient", use_container_width=True):
        if sample_path.exists():
            sample_df = pd.read_csv(sample_path)
            # Select a random row from the sample data
            random_sample = sample_df.sample(n=1).iloc[0]
            # Only load the feature columns, exclude target columns
            exclude_cols = ['num', 'risk_code', 'risk']
            raw_dict = {k: v for k, v in random_sample.to_dict().items() if k not in exclude_cols}

            # Coerce categorical fields to ints so selectboxes pick the right option
            sample_dict = {}
            for k, v in raw_dict.items():
                if k in CATEGORICAL_OPTIONS:
                    if pd.isna(v):
                        sample_dict[k] = None
                    else:
                        sample_dict[k] = int(v)
                else:
                    # For numeric values, avoid NaN defaults; use None so the field stays empty
                    sample_dict[k] = None if pd.isna(v) else v

            st.session_state["form_values"] = sample_dict
            st.success("[OK] Random sample patient loaded into form!")
            st.rerun()
        else:
            st.warning("Sample file not found.")
    st.markdown("---")
    st.caption("Models loaded from models/ directory")

# Initialize form state with smart defaults
if "form_values" not in st.session_state:
    st.session_state["form_values"] = {**DEFAULT_VALUES}

st.subheader("Enter Patient Data")
st.caption("All fields are optional. Missing values will be estimated based on typical patient data.")

with st.form("patient-form", clear_on_submit=False):
    cols = st.columns(3)
    sections = [
        (None, ["age", "sex", "cp", "trestbps", "thalach"]),
        (None, ["chol", "fbs", "oldpeak", "ca"]),
        (None, ["restecg", "exang", "slope", "thal"]),
    ]

    inputs: Dict[str, Any] = {}

    for col_idx, (title, fields) in enumerate(sections):
        with cols[col_idx]:
            if title:
                st.markdown(f"<div class='card'><div class='card-title'>{title}</div>", unsafe_allow_html=True)
            for feat in fields:
                label = FEATURE_LABELS.get(feat, feat)
                help_text = FEATURE_HELP.get(feat, "")
                default_val_raw = st.session_state["form_values"].get(feat, DEFAULT_VALUES.get(feat, 0))

                if feat in CATEGORICAL_OPTIONS:
                    default_val = int(default_val_raw) if default_val_raw is not None else None
                    options = CATEGORICAL_OPTIONS[feat]
                    # Default to "Not Available" (index 0)
                    idx = 0
                    if default_val is not None:
                        idx = next((i for i, opt in enumerate(options) if opt["value"] == default_val), 0)
                    choice = st.selectbox(
                        label,
                        options=options,
                        format_func=lambda o: o["label"],
                        index=idx,
                        key=f"sel-{feat}",
                        help=help_text,
                    )
                    inputs[feat] = choice["value"]
                else:
                    min_v, max_v = NUMERIC_RANGES.get(feat, (None, None))
                    # Decide numeric type based on range metadata: any float in range -> use float
                    use_float = any(isinstance(x, float) for x in (min_v, max_v))

                    # Generic placeholders independent of loaded sample values
                    example_default = DEFAULT_VALUES.get(feat)
                    if use_float:
                        placeholder_text = (
                            f"e.g., {float(example_default):.1f}" if example_default is not None else "e.g., 0.0"
                        )
                    else:
                        placeholder_text = (
                            f"e.g., {int(example_default)}" if example_default is not None else "e.g., 0"
                        )

                    # Use actual loaded values for the field default; leave empty if None/NaN
                    is_nan = isinstance(default_val_raw, float) and pd.isna(default_val_raw)
                    if default_val_raw is None or is_nan:
                        text_default = ""
                    else:
                        text_default = (
                            f"{float(default_val_raw):.1f}" if use_float else str(int(default_val_raw))
                        )

                    # Use text_input to avoid +/- buttons
                    text_val = st.text_input(
                        label,
                        value=text_default,
                        key=f"num-{feat}",
                        help=help_text,
                        placeholder=placeholder_text,
                    )
                    
                    # Convert text to number if provided
                    if text_val.strip():
                        try:
                            if use_float:
                                inputs[feat] = float(text_val)
                            else:
                                inputs[feat] = int(text_val)
                        except ValueError:
                            inputs[feat] = None
                            st.error(f"Invalid number for {label}")
                    else:
                        inputs[feat] = None
            st.markdown("</div>", unsafe_allow_html=True)

    submitted = st.form_submit_button("Predict Risk", type="primary", use_container_width=True)

if submitted:
    st.session_state["form_values"] = inputs
    validation_errors = validate_inputs(inputs)
    missing_fields = get_missing_fields(inputs)
    
    if validation_errors:
        st.error("Please correct these fields:\n\n• " + "\n• ".join(validation_errors))
    elif artifacts is None:
        st.error("Model artifacts are missing. Please train or place models in the models/ folder.")
    else:
        # Show warning for missing fields
        if missing_fields:
            st.warning(
                f"[WARNING] **Missing Data Detected** ({len(missing_fields)} field{'s' if len(missing_fields) > 1 else ''})\n\n"
                f"The following fields are missing and will be estimated using typical patient values:\n\n• "
                + "\n• ".join(missing_fields[:10])  # Show max 10 fields
                + ("\n• ...and more" if len(missing_fields) > 10 else "")
                + "\n\nPrediction accuracy may be reduced with incomplete data."
            )
        
        result = predict_one(inputs, artifacts)
        risk = result.get("risk", "-")
        proba = result.get("probability", 0.0)

        st.markdown("---")
        st.subheader("Prediction Results")
        
        badge_html = risk_badge(risk, proba)
        next_step = RISK_STEPS.get(risk, "Review with a clinician.")

        st.markdown(badge_html, unsafe_allow_html=True)
        st.success(f"Recommendation: {next_step}")

        # If model provides multiclass probabilities, visualize them
        if isinstance(result.get("probas"), dict) and result["probas"]:
            st.markdown("#### Class Probabilities")
            prob_df = (
                pd.DataFrame([
                    {"Risk": k, "Probability": v} for k, v in result["probas"].items()
                ])
                .sort_values("Probability", ascending=False)
            )
            # Enforce order Low, Medium, High if present
            order = [r for r in ["Low", "Medium", "High"] if r in prob_df["Risk"].values]
            if order:
                prob_df["Risk"] = pd.Categorical(prob_df["Risk"], categories=order, ordered=True)
                prob_df = prob_df.sort_values("Risk")
            fig_probs = px.bar(
                prob_df,
                x="Risk",
                y="Probability",
                color="Risk",
                color_discrete_map={"Low": RISK_COLORS["Low"], "Medium": RISK_COLORS["Medium"], "High": RISK_COLORS["High"]},
                range_y=[0, 1],
                title="Predicted Class Probabilities",
            )
            st.plotly_chart(fig_probs, use_container_width=True)

        # Persist to PostgreSQL (default) or fall back to CSV if DB unavailable
        row_to_save = {
            "timestamp": datetime.now(),
            "model": model_choice,
            "risk": risk,
            "probability": proba,
            "inputs": inputs,
        }

        history_df: pd.DataFrame
        if db_ready and db_engine is not None:
            try:
                save_prediction(db_engine, row_to_save)
                history_df = fetch_recent_predictions(db_engine, limit=200)
            except SQLAlchemyError as save_err:
                st.warning(f"Could not save to database, using local CSV instead. ({save_err})")
                history_df = pd.DataFrame()
        else:
            history_df = pd.DataFrame()

        # CSV fallback (keeps functionality even if DB is down)
        if history_df.empty:
            history_path = Path("reports/prediction_history.csv")
            history_path.parent.mkdir(exist_ok=True)
            fallback_row = {**inputs, **result, "timestamp": row_to_save["timestamp"].isoformat(), "model": model_choice}
            if history_path.exists():
                history_df = pd.read_csv(history_path)
                history_df = pd.concat([history_df, pd.DataFrame([fallback_row])], ignore_index=True)
            else:
                history_df = pd.DataFrame([fallback_row])
            history_df.to_csv(history_path, index=False)

        st.markdown("---")
        st.subheader("Recent Predictions")
        if history_df.empty:
            st.info("No history available yet.")
        else:
            df_show = history_df.copy()
            if "timestamp" in df_show:
                df_show["timestamp"] = pd.to_datetime(df_show["timestamp"])
                df_show = df_show.sort_values("timestamp", ascending=False)
            df_show = df_show.head(20)
            
            # Map model codes to readable names
            model_name_map = {
                "random_forest": "Random Forest",
                "logreg": "Logistic Regression",
                "ann": "Neural Network"
            }
            df_show["Model"] = df_show["model"].map(model_name_map).fillna(df_show["model"])
            df_show["Risk Level"] = df_show["risk"].apply(lambda r: f"{r}")
            df_show["Confidence"] = df_show["probability"].apply(lambda p: f"{p:.1%}")
            df_show["Date & Time"] = df_show["timestamp"].dt.strftime("%Y-%m-%d %I:%M %p")
            
            st.dataframe(
                df_show[["Date & Time", "Model", "Risk Level", "Confidence"]],
                use_container_width=True,
                hide_index=True,
            )

            # Risk trend over time
            if len(df_show) > 1:
                st.markdown("### Health Risk Trends Over Time")
                df_trend = df_show.sort_values("timestamp")
                # Create a meaningful trend showing risk levels over time
                fig_trend = px.scatter(
                    df_trend,
                    x="timestamp",
                    y="risk",
                    color="risk",
                    color_discrete_map=RISK_COLORS,
                    size="probability",
                    hover_data=["Model", "Confidence"],
                    title="Risk Level Predictions Over Time",
                    labels={"risk": "Risk Level", "timestamp": "Date & Time"},
                    category_orders={"risk": ["Low", "Medium", "High"]}
                )
                fig_trend.update_traces(marker=dict(size=12, line=dict(width=1, color='white')))
                st.plotly_chart(fig_trend, use_container_width=True)

            # Risk distribution visualization
            st.markdown("### Risk Distribution (last 20)")
            risk_counts = df_show["risk"].value_counts().reset_index()
            risk_counts.columns = ["risk", "count"]
            fig_bar = px.bar(
                risk_counts,
                x="risk",
                y="count",
                color="risk",
                title="Risk Bands",
            )
            st.plotly_chart(fig_bar, use_container_width=True)

            # Download report
            csv_bytes = history_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Prediction History (CSV)",
                data=csv_bytes,
                file_name="prediction_history.csv",
                mime="text/csv",
                use_container_width=True,
            )

st.markdown("---")

# Show Recent Predictions (visible even without submission)
st.subheader("Recent Predictions")
history_df_final = pd.DataFrame()

# Try to fetch from database first, then fall back to CSV
if db_ready and db_engine is not None:
    try:
        history_df_final = fetch_recent_predictions(db_engine, limit=200)
    except Exception as e:
        st.caption(f"[Note] Could not fetch from database: {e}")
        history_df_final = pd.DataFrame()

# CSV fallback if database is not available or empty
if history_df_final.empty:
    history_path = Path("reports/prediction_history.csv")
    if history_path.exists():
        try:
            history_df_final = pd.read_csv(history_path)
        except Exception:
            history_df_final = pd.DataFrame()

if not history_df_final.empty:
    df_show = history_df_final.copy()
    if "timestamp" in df_show:
        df_show["timestamp"] = pd.to_datetime(df_show["timestamp"])
        df_show = df_show.sort_values("timestamp", ascending=False)
    df_show = df_show.head(20)
    
    model_name_map = {
        "random_forest": "Random Forest",
        "logreg": "Logistic Regression",
        "ann": "Neural Network"
    }
    df_show["Model"] = df_show["model"].map(model_name_map).fillna(df_show["model"])
    df_show["Risk Level"] = df_show["risk"].apply(lambda r: f"{r}")
    df_show["Confidence"] = df_show["probability"].apply(lambda p: f"{p:.1%}")
    df_show["Date & Time"] = df_show["timestamp"].dt.strftime("%Y-%m-%d %I:%M %p")
    
    st.dataframe(
        df_show[["Date & Time", "Model", "Risk Level", "Confidence"]],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No prediction history available yet. Make a prediction to get started!")

st.markdown("---")

# Optional: Dataset insights using local Cleveland file
with st.expander("Dataset Insights (Cleveland sample)", expanded=False):
    cle_path = Path("data/raw/heart_cleveland.csv")
    if cle_path.exists():
        try:
            cle = pd.read_csv(cle_path)
            # Support both new risk columns and original num
            if "risk" in cle.columns:
                rc = cle["risk"].value_counts().reindex(["Low", "Medium", "High"]).fillna(0).reset_index()
                rc.columns = ["Risk", "Count"]
            elif "num" in cle.columns:
                # Map num 0-Low, 1-2-Medium, 3-4-High
                tmp = cle["num"].map(lambda v: "Low" if v == 0 else ("Medium" if v in [1, 2] else "High"))
                rc = tmp.value_counts().reindex(["Low", "Medium", "High"]).fillna(0).reset_index()
                rc.columns = ["Risk", "Count"]
            else:
                rc = pd.DataFrame({"Risk": ["Low", "Medium", "High"], "Count": [0, 0, 0]})
            fig_dist = px.bar(
                rc,
                x="Risk",
                y="Count",
                color="Risk",
                color_discrete_map={"Low": RISK_COLORS["Low"], "Medium": RISK_COLORS["Medium"], "High": RISK_COLORS["High"]},
                title="Risk Distribution in Dataset",
            )
            st.plotly_chart(fig_dist, use_container_width=True)
        except Exception as e:
            st.caption(f"Could not load dataset insights: {e}")

st.subheader("Model Performance Comparison")
st.caption("Performance metrics from training on heart disease dataset")

report_path = Path("models/training_report.json")
if report_path.exists():
    with open(report_path) as f:
        rep = json.load(f)
    
    # Display metrics in organized cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>Logistic Regression</div>", unsafe_allow_html=True)
        if "logreg_train" in rep:
            lr_train = rep["logreg_train"]
            st.metric("Train AUC", f"{lr_train.get('auc', 0):.4f}")
            st.metric("Train Accuracy", f"{lr_train.get('acc', 0):.4f}")
            st.metric("Train F1 Score", f"{lr_train.get('f1', 0):.4f}")
        if "logreg_test_auc" in rep:
            st.metric("Test AUC", f"{rep['logreg_test_auc']:.4f}")
        st.caption("Fast, interpretable baseline model")
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>Random Forest</div>", unsafe_allow_html=True)
        if "rf_train" in rep:
            rf_train = rep["rf_train"]
            st.metric("Train AUC", f"{rf_train.get('auc', 0):.4f}")
            st.metric("Train Accuracy", f"{rf_train.get('acc', 0):.4f}")
            st.metric("Train F1 Score", f"{rf_train.get('f1', 0):.4f}")
        if "rf_test_auc" in rep:
            st.metric("Test AUC", f"{rep['rf_test_auc']:.4f}")
        st.caption("Ensemble method with feature importance")
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col3:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>Neural Network</div>", unsafe_allow_html=True)
        if "ann_train" in rep:
            ann_train = rep["ann_train"]
            st.metric("Train AUC", f"{ann_train.get('auc', 0):.4f}")
            st.metric("Train Accuracy", f"{ann_train.get('acc', 0):.4f}")
            st.metric("Train F1 Score", f"{ann_train.get('f1', 0):.4f}")
            if "epochs_trained" in ann_train:
                st.caption(f"Epochs: {ann_train['epochs_trained']}")
        if "ann_test_auc" in rep:
            st.metric("Test AUC", f"{rep['ann_test_auc']:.4f}")
        st.caption("Deep learning with regularization")
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Comparison chart
    st.markdown("### Test AUC Comparison")
    test_aucs = {
        "Logistic Regression": rep.get("logreg_test_auc", 0),
        "Random Forest": rep.get("rf_test_auc", 0),
        "Neural Network": rep.get("ann_test_auc", 0),
    }
    df_comparison = pd.DataFrame({
        "Model": list(test_aucs.keys()),
        "Test AUC": list(test_aucs.values())
    })
    fig_auc = px.bar(df_comparison, x="Model", y="Test AUC", title="Test AUC by Model", color="Model")
    st.plotly_chart(fig_auc, use_container_width=True)
    
    # Expandable raw JSON
    with st.expander("View Raw Training Report (JSON)"):
        st.json(rep)
