"""Patient form helpers for the Streamlit heart disease app."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

import pandas as pd
import streamlit as st

from app.ui_components import (
    calculate_form_completion,
    render_form_field_group,
    render_progress_bar,
)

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

NUMERIC_RANGES: Dict[str, Tuple[float, float]] = {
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

FORM_WIDGET_KEYS = [
    "sel-age",
    "num-age",
    "sel-sex",
    "num-sex",
    "sel-cp",
    "num-cp",
    "sel-trestbps",
    "num-trestbps",
    "sel-chol",
    "num-chol",
    "sel-fbs",
    "num-fbs",
    "sel-restecg",
    "num-restecg",
    "sel-thalach",
    "num-thalach",
    "sel-exang",
    "num-exang",
    "sel-oldpeak",
    "num-oldpeak",
    "sel-slope",
    "num-slope",
    "sel-ca",
    "num-ca",
    "sel-thal",
    "num-thal",
]


def get_numeric_placeholder(feature_name: str, use_float: bool) -> str:
    """Return a field-specific placeholder example for numeric inputs."""
    return PLACEHOLDER_EXAMPLES.get(
        feature_name,
        "e.g., 1.0" if use_float else "e.g., 1",
    )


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


def reset_patient_form() -> None:
    """Clear saved widget values so the patient form redraws with defaults."""
    st.session_state["form_values"] = {**DEFAULT_VALUES}
    for key in FORM_WIDGET_KEYS:
        st.session_state.pop(key, None)
    st.rerun()


def _render_feature(feature_name: str) -> Any:
    label = FEATURE_LABELS.get(feature_name, feature_name)
    help_text = FEATURE_HELP.get(feature_name, "")
    default_val_raw = st.session_state["form_values"].get(feature_name, DEFAULT_VALUES.get(feature_name, 0))

    if feature_name in CATEGORICAL_OPTIONS:
        default_val = int(default_val_raw) if default_val_raw is not None else None
        options = CATEGORICAL_OPTIONS[feature_name]
        idx = next((i for i, opt in enumerate(options) if opt["value"] == default_val), 0)
        choice = st.selectbox(
            label,
            options=options,
            format_func=lambda o: o["label"],
            index=idx,
            key=f"sel-{feature_name}",
            help=help_text,
        )
        return choice["value"]

    min_v, max_v = NUMERIC_RANGES.get(feature_name, (None, None))
    use_float = any(isinstance(x, float) for x in (min_v, max_v))
    placeholder_text = get_numeric_placeholder(feature_name, use_float)

    is_nan = isinstance(default_val_raw, float) and pd.isna(default_val_raw)
    text_default = "" if (default_val_raw is None or is_nan) else (
        f"{float(default_val_raw):.1f}" if use_float else str(int(default_val_raw))
    )

    text_val = st.text_input(
        label,
        value=text_default,
        key=f"num-{feature_name}",
        help=help_text,
        placeholder=placeholder_text,
    )

    if not text_val.strip():
        return None

    try:
        return float(text_val) if use_float else int(text_val)
    except ValueError:
        st.error(f"Invalid number for {label}")
        return None


def render_patient_form() -> tuple[Dict[str, Any], bool, bool]:
    """Render the patient form and return inputs plus submit/reset state."""
    if "form_values" not in st.session_state:
        st.session_state["form_values"] = {**DEFAULT_VALUES}

    with st.form("patient-form", clear_on_submit=False):
        form_col1, form_col2 = st.columns(2)

        with form_col1:
            st.markdown(render_form_field_group("Demographics & Vital Signs", "👤"), unsafe_allow_html=True)
            inputs_demo = {feat: _render_feature(feat) for feat in ["age", "sex", "trestbps", "thalach"]}

        with form_col2:
            st.markdown(render_form_field_group("Symptoms & Laboratory Results", "🩺"), unsafe_allow_html=True)
            inputs_labs = {feat: _render_feature(feat) for feat in ["cp", "chol", "fbs", "exang"]}

        st.markdown(render_form_field_group("ECG & Diagnostic Results"), unsafe_allow_html=True)
        diag_col1, diag_col2, diag_col3, diag_col4 = st.columns(4)
        inputs_diag: Dict[str, Any] = {}

        with diag_col1:
            inputs_diag["oldpeak"] = _render_feature("oldpeak")
        with diag_col2:
            inputs_diag["slope"] = _render_feature("slope")
        with diag_col3:
            inputs_diag["ca"] = _render_feature("ca")
        with diag_col4:
            inputs_diag["thal"] = _render_feature("thal")
        with diag_col1:
            inputs_diag["restecg"] = _render_feature("restecg")

        inputs: Dict[str, Any] = {**inputs_demo, **inputs_labs, **inputs_diag}

        completion = calculate_form_completion(inputs)
        st.markdown(render_progress_bar(completion), unsafe_allow_html=True)

        st.divider()
        col_btn1, col_btn2 = st.columns([3, 1])
        with col_btn1:
            submitted = st.form_submit_button("Predict Risk", type="primary", use_container_width=True)
        with col_btn2:
            reset_clicked = st.form_submit_button("Reset Form", type="primary", use_container_width=True)

    return inputs, submitted, reset_clicked
