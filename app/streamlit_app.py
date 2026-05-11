import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError

# Ensure project root is on the import path for `src` package
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.hdp.config import DATABASE_URL
from src.hdp.inference import load_artifacts, predict_one
from app.patient_form import (
    FEATURE_LABELS,
    get_missing_fields,
    render_patient_form,
    reset_patient_form,
    validate_inputs,
)
from app.history_tab import render_history_tab
from app.model_info_tab import render_model_info_tab
from app.database_helpers import (
    get_db_engine,
    ensure_predictions_table,
    save_prediction,
    fetch_recent_predictions,
)
from app.ui_components import (
    get_professional_theme,
    render_risk_result_card,
    render_recommendation,
    render_clinical_rationale,
    COLORS,
)
from app.pdf_generator import generate_pdf_report

st.set_page_config(page_title="Heart Disease Prediction using DL", layout="wide")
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


def set_theme() -> None:
    """Apply professional healthcare-themed styling to the app."""
    st.markdown(get_professional_theme(), unsafe_allow_html=True)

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

    inputs, submitted, reset_clicked = render_patient_form()

    if reset_clicked:
        reset_patient_form()
    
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
    render_history_tab(db_ready, db_engine)

# ===========================
# TAB 3: MODEL INFO
# ===========================
with tab_info:
    render_model_info_tab()


st.divider()
st.caption("© Virtual University of Pakistan | Final Year Project | Supervisor: Laraib Sana")
