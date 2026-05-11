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
from app.ui_components import (
    get_professional_theme,
    render_risk_result_card,
    render_form_field_group,
    render_recommendation,
    calculate_form_completion,
    render_progress_bar,
    render_clinical_rationale,
    COLORS,
)
from app.pdf_generator import generate_pdf_report

st.set_page_config(page_title="Heart Disease Prediction using DL", layout="wide")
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
    "age": (0, 100),
    "trestbps": (70, 220),
    "chol": (100, 600),
    "thalach": (60, 220),
    "oldpeak": (0.0, 6.5),
    "ca": (0, 4),
}

PLACEHOLDER_EXAMPLES: Dict[str, str] = {
    "age": "e.g., 35",
    "trestbps": "e.g., 120",
    "chol": "e.g., 200",
    "thalach": "e.g., 150",
    "oldpeak": "e.g., 1.0",
    "ca": "e.g., 1",
}

DEFAULT_VALUES: Dict[str, Any] = {
    "age": None,
    "sex": None,
    "cp": None,
    "trestbps": None,
    "chol": None,
    "fbs": None,
    "restecg": None,
    "thalach": None,
    "exang": None,
    "oldpeak": None,
    "slope": None,
    "ca": None,
    "thal": None,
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
    """Apply professional healthcare-themed styling to the app."""
    st.markdown(get_professional_theme(), unsafe_allow_html=True)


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


def get_numeric_placeholder(feature_name: str, use_float: bool) -> str:
    """Return a field-specific placeholder example for numeric inputs."""
    return PLACEHOLDER_EXAMPLES.get(
        feature_name,
        "e.g., 1.0" if use_float else "e.g., 1",
    )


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

# ===========================
# MAIN APP LAYOUT
# ===========================

# Header with app title
col_title, col_info = st.columns([3, 1])
with col_title:
    st.title("❤️ Heart Disease Risk Prediction")
    st.caption("AI-powered risk assessment using deep learning and ensemble methods")

with col_info:
    st.metric("Models Available", 3, delta="RF • LR • NN")

st.markdown("---")

# Sidebar configuration
with st.sidebar:
    st.header("Configuration")
    model_choice = st.selectbox(
        "Select Prediction Model",
        ["random_forest", "logreg", "ann"],
        index=0,
        format_func=lambda x: {
            "random_forest": "Random Forest",
            "logreg": "Logistic Regression",
            "ann": "Neural Network"
        }.get(x, x),
        help="Choose the machine learning model for predictions"
    )
    
    artifacts = None
    try:
        if model_choice == "ann":
            with st.spinner("Loading Neural Network model..."):
                artifacts = get_artifacts(model_choice)
        else:
            artifacts = get_artifacts(model_choice)
    except Exception as e:
        error_str = str(e)
        missing_file = None
        if "No such file or directory" in error_str:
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
            "1. Train new models in the Training module\n"
            "2. Load pre-trained models\n"
            "3. Check that `models/` folder contains required files"
        )
    
    st.markdown("---")

# Create tabs for main content
tab_predict, tab_history, tab_info = st.tabs(["Predict Risk", "History & Analytics", "Model Info"])

# ===========================
# TAB 1: PREDICT RISK
# ===========================
with tab_predict:
    st.markdown("### Enter Patient Clinical Data")
    st.markdown("All fields are optional. Missing values will be estimated using typical patient data.")
    
    # Initialize form state
    if "form_values" not in st.session_state:
        st.session_state["form_values"] = {**DEFAULT_VALUES}
    
    with st.form("patient-form", clear_on_submit=False):
        # Form organized into medical categories
        form_col1, form_col2 = st.columns(2)
        
        # DEMOGRAPHICS & VITALS
        with form_col1:
            st.markdown(render_form_field_group("Demographics & Vital Signs", "👤"), unsafe_allow_html=True)
            
            inputs_demo = {}
            demo_fields = ["age", "sex", "trestbps", "thalach"]
            
            for feat in demo_fields:
                label = FEATURE_LABELS.get(feat, feat)
                help_text = FEATURE_HELP.get(feat, "")
                default_val_raw = st.session_state["form_values"].get(feat, DEFAULT_VALUES.get(feat, 0))
                
                if feat in CATEGORICAL_OPTIONS:
                    default_val = int(default_val_raw) if default_val_raw is not None else None
                    options = CATEGORICAL_OPTIONS[feat]
                    idx = next((i for i, opt in enumerate(options) if opt["value"] == default_val), 0)
                    choice = st.selectbox(
                        label,
                        options=options,
                        format_func=lambda o: o["label"],
                        index=idx,
                        key=f"sel-{feat}",
                        help=help_text,
                    )
                    inputs_demo[feat] = choice["value"]
                else:
                    min_v, max_v = NUMERIC_RANGES.get(feat, (None, None))
                    use_float = any(isinstance(x, float) for x in (min_v, max_v))
                    example_default = DEFAULT_VALUES.get(feat)
                    placeholder_text = get_numeric_placeholder(feat, use_float)
                    
                    is_nan = isinstance(default_val_raw, float) and pd.isna(default_val_raw)
                    text_default = "" if (default_val_raw is None or is_nan) else (
                        f"{float(default_val_raw):.1f}" if use_float else str(int(default_val_raw))
                    )
                    
                    text_val = st.text_input(
                        label,
                        value=text_default,
                        key=f"num-{feat}",
                        help=help_text,
                        placeholder=placeholder_text,
                    )
                    
                    if text_val.strip():
                        try:
                            inputs_demo[feat] = float(text_val) if use_float else int(text_val)
                        except ValueError:
                            inputs_demo[feat] = None
                            st.error(f"Invalid number for {label}")
                    else:
                        inputs_demo[feat] = None
        
        # LAB RESULTS & SYMPTOMS
        with form_col2:
            st.markdown(render_form_field_group("Symptoms & Laboratory Results", "🩺"), unsafe_allow_html=True)
            
            inputs_labs = {}
            lab_fields = ["cp", "chol", "fbs", "exang"]
            
            for feat in lab_fields:
                label = FEATURE_LABELS.get(feat, feat)
                help_text = FEATURE_HELP.get(feat, "")
                default_val_raw = st.session_state["form_values"].get(feat, DEFAULT_VALUES.get(feat, 0))
                
                if feat in CATEGORICAL_OPTIONS:
                    default_val = int(default_val_raw) if default_val_raw is not None else None
                    options = CATEGORICAL_OPTIONS[feat]
                    idx = next((i for i, opt in enumerate(options) if opt["value"] == default_val), 0)
                    choice = st.selectbox(
                        label,
                        options=options,
                        format_func=lambda o: o["label"],
                        index=idx,
                        key=f"sel-{feat}",
                        help=help_text,
                    )
                    inputs_labs[feat] = choice["value"]
                else:
                    min_v, max_v = NUMERIC_RANGES.get(feat, (None, None))
                    use_float = any(isinstance(x, float) for x in (min_v, max_v))
                    example_default = DEFAULT_VALUES.get(feat)
                    placeholder_text = get_numeric_placeholder(feat, use_float)
                    
                    is_nan = isinstance(default_val_raw, float) and pd.isna(default_val_raw)
                    text_default = "" if (default_val_raw is None or is_nan) else (
                        f"{float(default_val_raw):.1f}" if use_float else str(int(default_val_raw))
                    )
                    
                    text_val = st.text_input(
                        label,
                        value=text_default,
                        key=f"num-{feat}",
                        help=help_text,
                        placeholder=placeholder_text,
                    )
                    
                    if text_val.strip():
                        try:
                            inputs_labs[feat] = float(text_val) if use_float else int(text_val)
                        except ValueError:
                            inputs_labs[feat] = None
                            st.error(f"Invalid number for {label}")
                    else:
                        inputs_labs[feat] = None
        
        # DIAGNOSTIC RESULTS
        st.markdown(render_form_field_group("ECG & Diagnostic Results"), unsafe_allow_html=True)
        
        diag_col1, diag_col2, diag_col3, diag_col4 = st.columns(4)
        inputs_diag = {}
        diag_fields = [("oldpeak", diag_col1), ("slope", diag_col2), ("ca", diag_col3), ("thal", diag_col4), ("restecg", diag_col1)]
        
        for feat, col in diag_fields[:4]:
            with col:
                label = FEATURE_LABELS.get(feat, feat)
                help_text = FEATURE_HELP.get(feat, "")
                default_val_raw = st.session_state["form_values"].get(feat, DEFAULT_VALUES.get(feat, 0))
                
                if feat in CATEGORICAL_OPTIONS:
                    default_val = int(default_val_raw) if default_val_raw is not None else None
                    options = CATEGORICAL_OPTIONS[feat]
                    idx = next((i for i, opt in enumerate(options) if opt["value"] == default_val), 0)
                    choice = st.selectbox(
                        label,
                        options=options,
                        format_func=lambda o: o["label"],
                        index=idx,
                        key=f"sel-{feat}",
                        help=help_text,
                    )
                    inputs_diag[feat] = choice["value"]
                else:
                    min_v, max_v = NUMERIC_RANGES.get(feat, (None, None))
                    use_float = any(isinstance(x, float) for x in (min_v, max_v))
                    example_default = DEFAULT_VALUES.get(feat)
                    placeholder_text = get_numeric_placeholder(feat, use_float)
                    
                    is_nan = isinstance(default_val_raw, float) and pd.isna(default_val_raw)
                    text_default = "" if (default_val_raw is None or is_nan) else (
                        f"{float(default_val_raw):.1f}" if use_float else str(int(default_val_raw))
                    )
                    
                    text_val = st.text_input(
                        label,
                        value=text_default,
                        key=f"num-{feat}",
                        help=help_text,
                        placeholder=placeholder_text,
                    )
                    
                    if text_val.strip():
                        try:
                            inputs_diag[feat] = float(text_val) if use_float else int(text_val)
                        except ValueError:
                            inputs_diag[feat] = None
                            st.error(f"Invalid number for {label}")
                    else:
                        inputs_diag[feat] = None
        
        # Add restecg to last column
        with diag_col1:
            feat = "restecg"
            label = FEATURE_LABELS.get(feat, feat)
            help_text = FEATURE_HELP.get(feat, "")
            default_val_raw = st.session_state["form_values"].get(feat, DEFAULT_VALUES.get(feat, 0))
            
            default_val = int(default_val_raw) if default_val_raw is not None else None
            options = CATEGORICAL_OPTIONS[feat]
            idx = next((i for i, opt in enumerate(options) if opt["value"] == default_val), 0)
            choice = st.selectbox(
                label,
                options=options,
                format_func=lambda o: o["label"],
                index=idx,
                key=f"sel-{feat}",
                help=help_text,
            )
            inputs_diag[feat] = choice["value"]
        
        # Combine all inputs
        inputs: Dict[str, Any] = {**inputs_demo, **inputs_labs, **inputs_diag}
        
        # Form completion progress
        completion = calculate_form_completion(inputs)
        st.markdown(render_progress_bar(completion), unsafe_allow_html=True)
        
        # Submit button
        st.divider()
        col_btn1, col_btn2 = st.columns([3, 1])
        with col_btn1:
            submitted = st.form_submit_button("Predict Risk", type="primary", use_container_width=True)
        with col_btn2:
            st.form_submit_button("Reset Form", use_container_width=True)
    
    # Process prediction
    if submitted:
        st.session_state["form_values"] = inputs
        validation_errors = validate_inputs(inputs)
        missing_fields = get_missing_fields(inputs)
        
        if validation_errors:
            st.error("Please correct these fields:\n\n• " + "\n• ".join(validation_errors))
        elif artifacts is None:
            st.error("Model artifacts are missing. Please configure a model in the sidebar.")
        else:
            if missing_fields:
                st.warning(
                    f"**Missing Data** ({len(missing_fields)} field{'s' if len(missing_fields) > 1 else ''})\n\n"
                    f"The following will be estimated:\n• " + "\n• ".join(missing_fields[:8])
                    + ("\n• ...and more" if len(missing_fields) > 8 else "")
                )
            
            result = predict_one(inputs, artifacts)
            risk = result.get("risk", "-")
            proba = result.get("probability", 0.0)
            
            st.divider()
            st.markdown("### Prediction Results")
            
            # Risk result card
            st.markdown(render_risk_result_card(risk, proba), unsafe_allow_html=True)
            
            # Clinical recommendation
            next_step = RISK_STEPS.get(risk, "Review with a clinician.")
            st.markdown(render_recommendation(risk, next_step), unsafe_allow_html=True)
            
            # Class probabilities
            if isinstance(result.get("probas"), dict) and result["probas"]:
                col_prob1, col_prob2 = st.columns([2, 1])
                
                with col_prob1:
                    st.markdown("#### Class Probability Distribution")
                    prob_df = pd.DataFrame([
                        {"Risk": k, "Probability": v} for k, v in result["probas"].items()
                    ])
                    order = [r for r in ["Low", "Medium", "High"] if r in prob_df["Risk"].values]
                    if order:
                        prob_df["Risk"] = pd.Categorical(prob_df["Risk"], categories=order, ordered=True)
                        prob_df = prob_df.sort_values("Risk")
                    
                    fig_probs = px.bar(
                        prob_df,
                        x="Risk",
                        y="Probability",
                        color="Risk",
                        color_discrete_map={"Low": COLORS["success"], "Medium": COLORS["warning"], "High": COLORS["danger"]},
                        range_y=[0, 1],
                        title="Predicted Risk Probabilities",
                        labels={"Probability": "Confidence"},
                    )
                    fig_probs.update_layout(showlegend=False, height=300)
                    st.plotly_chart(fig_probs, use_container_width=True)
                
                with col_prob2:
                    st.markdown("#### Breakdown")
                    for risk_level in ["Low", "Medium", "High"]:
                        if risk_level in result["probas"]:
                            prob = result["probas"][risk_level]
                            st.metric(f"{risk_level} Risk", f"{prob:.1%}")
            
            # Clinical rationale
            st.markdown("#### Clinical Rationale")
            st.info(render_clinical_rationale(inputs))
            
            # Save to database/CSV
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
                except SQLAlchemyError:
                    history_df = pd.DataFrame()
            else:
                history_df = pd.DataFrame()
            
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
            
            # PDF Export
            st.divider()
            st.markdown("#### Export Report")
            
            try:
                pdf_bytes = generate_pdf_report(
                    prediction_result=result,
                    patient_inputs=inputs,
                    model_name=model_choice,
                    feature_labels=FEATURE_LABELS,
                    risk_steps=RISK_STEPS,
                )
                
                col_pdf1, col_pdf2, col_pdf3 = st.columns(3)
                with col_pdf1:
                    st.download_button(
                        "Download PDF Report",
                        data=pdf_bytes,
                        file_name=f"heart_prediction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
            except Exception as e:
                st.warning(f"Could not generate PDF: {e}")

# ===========================
# TAB 2: HISTORY & ANALYTICS
# ===========================
with tab_history:
    st.markdown("### Prediction History & Analytics")
    st.markdown("View past predictions and track risk trends over time.")
    
    history_df_view = pd.DataFrame()
    
    if db_ready and db_engine is not None:
        try:
            history_df_view = fetch_recent_predictions(db_engine, limit=200)
        except Exception:
            history_df_view = pd.DataFrame()
    
    if history_df_view.empty:
        history_path = Path("reports/prediction_history.csv")
        if history_path.exists():
            try:
                history_df_view = pd.read_csv(history_path)
            except Exception:
                history_df_view = pd.DataFrame()
    
    if not history_df_view.empty:
        risk_order = ["Low", "Medium", "High"]
        df_display = history_df_view.copy()
        if "timestamp" in df_display.columns:
            df_display["timestamp"] = pd.to_datetime(df_display["timestamp"], errors="coerce")
        else:
            df_display["timestamp"] = pd.NaT

        if "risk" in df_display.columns:
            df_display["risk"] = df_display["risk"].fillna("Unknown").astype(str)
        else:
            df_display["risk"] = "Unknown"

        if "probability" in df_display.columns:
            df_display["probability"] = pd.to_numeric(df_display["probability"], errors="coerce").fillna(0.0)
        else:
            df_display["probability"] = 0.0

        df_display = df_display.sort_values("timestamp", ascending=False, na_position="last")
        
        df_display = df_display.head(100)
        
        model_name_map = {
            "random_forest": "Random Forest",
            "logreg": "Logistic Regression",
            "ann": "Neural Network"
        }
        df_display["Model"] = df_display["model"].map(model_name_map).fillna(df_display["model"])
        df_display["Risk"] = df_display["risk"]
        df_display["Confidence"] = df_display["probability"].apply(lambda p: f"{p:.1%}")
        df_display["Date"] = df_display["timestamp"].dt.strftime("%Y-%m-%d %H:%M")
        
        # Summary statistics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Predictions", len(history_df_view))
        with col2:
            low_count = (history_df_view["risk"] == "Low").sum()
            st.metric("Low Risk", low_count, f"{100*low_count/len(history_df_view):.0f}%")
        with col3:
            med_count = (history_df_view["risk"] == "Medium").sum()
            st.metric("Medium Risk", med_count, f"{100*med_count/len(history_df_view):.0f}%")
        with col4:
            high_count = (history_df_view["risk"] == "High").sum()
            st.metric("High Risk", high_count, f"{100*high_count/len(history_df_view):.0f}%")
        
        st.divider()
        
        # Display data table
        st.markdown("#### Recent Predictions")
        st.dataframe(
            df_display[["Date", "Model", "Risk", "Confidence"]],
            use_container_width=True,
            hide_index=True,
        )

        
        
        # Visualizations
        if len(df_display) > 1:
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                st.markdown("#### Risk Trend Over Time")
                df_trend = df_display[df_display["risk"].isin(risk_order)].sort_values("timestamp")
                fig_trend = px.scatter(
                    df_trend,
                    x="timestamp",
                    y="risk",
                    color="risk",
                    category_orders={"risk": risk_order},
                    color_discrete_map={"Low": COLORS["success"], "Medium": COLORS["warning"], "High": COLORS["danger"]},
                    size="probability",
                    title="Risk Predictions Timeline",
                    labels={"risk": "Risk Level", "timestamp": "Date", "probability": "Confidence"},
                )
                fig_trend.update_traces(marker=dict(size=10, line=dict(width=1, color='white')))
                st.plotly_chart(fig_trend, use_container_width=True)
            
            with col_chart2:
                st.markdown("#### Risk Distribution")
                risk_counts = df_display["risk"].value_counts().reset_index()
                risk_counts.columns = ["risk", "count"]
                risk_counts["order"] = risk_counts["risk"].map({"Low": 0, "Medium": 1, "High": 2})
                risk_counts = risk_counts[risk_counts["risk"].isin(risk_order)].sort_values("order")
                
                fig_dist = px.pie(
                    risk_counts,
                    values="count",
                    names="risk",
                    color="risk",
                    category_orders={"risk": risk_order},
                    color_discrete_map={"Low": COLORS["success"], "Medium": COLORS["warning"], "High": COLORS["danger"]},
                    title="Risk Distribution",
                )
                st.plotly_chart(fig_dist, use_container_width=True)
        
        # Download options
        st.divider()
        st.markdown("#### Data Export")
        
        col_csv, _ = st.columns(2)
        with col_csv:
            csv_bytes = history_df_view.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download CSV",
                data=csv_bytes,
                file_name=f"prediction_history_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
            )
    else:
        st.info("No prediction history yet. Make a prediction to get started!")

# ===========================
# TAB 3: MODEL INFO
# ===========================
with tab_info:
    st.markdown("### Model Information & Performance")
    
    report_path = Path("models/training_report.json")
    if report_path.exists():
        with open(report_path) as f:
            rep = json.load(f)
        
        # Model descriptions
        st.markdown("#### Available Models")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **Random Forest**
            - Ensemble of decision trees
            - Feature importance analysis
            - Recommended for this dataset
            """)
            if "rf_test_auc" in rep:
                st.metric("Test AUC", f"{rep['rf_test_auc']:.4f}")
        
        with col2:
            st.markdown("""
            **Logistic Regression**
            - Linear classification model
            - Fast inference
            - Interpretable coefficients
            """)
            if "logreg_test_auc" in rep:
                st.metric("Test AUC", f"{rep['logreg_test_auc']:.4f}")
        
        with col3:
            st.markdown("""
            **Neural Network**
            - Deep learning model
            - Captures non-linear patterns
            - Higher computational cost
            """)
            if "ann_test_auc" in rep:
                st.metric("Test AUC", f"{rep['ann_test_auc']:.4f}")
        
        st.divider()
        
        # Detailed metrics
        st.markdown("#### Training Metrics Comparison")
        
        metrics_data = []
        for model_type, prefix in [("Random Forest", "rf"), ("Logistic Regression", "logreg"), ("Neural Network", "ann")]:
            if f"{prefix}_train" in rep:
                train_metrics = rep[f"{prefix}_train"]
                test_auc = rep.get(f"{prefix}_test_auc", 0)
                metrics_data.append({
                    "Model": model_type,
                    "Train AUC": f"{train_metrics.get('auc', 0):.4f}",
                    "Test AUC": f"{test_auc:.4f}",
                    "Train Accuracy": f"{train_metrics.get('acc', 0):.4f}",
                    "Train F1": f"{train_metrics.get('f1', 0):.4f}",
                })
        
        if metrics_data:
            metrics_df = pd.DataFrame(metrics_data)
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)
        
        st.divider()
        
        st.markdown("#### Clinical Features")
        st.markdown("""
        The model analyzes **13 clinical parameters**:
        
        **Demographics:**
        - Age, Sex
        
        **Vital Signs:**
        - Resting Blood Pressure, Max Heart Rate
        
        **Laboratory:**
        - Serum Cholesterol, Fasting Blood Sugar
        
        **Clinical Symptoms:**
        - Chest Pain Type, Exercise-Induced Angina
        
        **Diagnostic:**
        - Resting ECG, ST Depression, ST Slope, Major Vessels, Thalassemia Status
        
        **Output:**
        - 3-class risk stratification: Low / Medium / High
        """)
    else:
        st.info("Training report not found. Generate it by training models.")


st.divider()
st.caption("© Virtual University of Pakistan | Final Year Project | Supervisor: Laraib Sana")
