"""Model information tab for the Streamlit heart disease app."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


def render_model_info_tab() -> None:
    """Render the model information and performance tab."""
    st.markdown("### Model Information & Performance")

    report_path = Path("models/training_report.json")
    if report_path.exists():
        with open(report_path) as f:
            rep = json.load(f)

        st.markdown("#### Available Models")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(
                """
                **Random Forest**
                - Ensemble of decision trees
                - Feature importance analysis
                - Recommended for this dataset
                """
            )
            if "rf_test_auc" in rep:
                st.metric("Test AUC", f"{rep['rf_test_auc']:.4f}")

        with col2:
            st.markdown(
                """
                **Logistic Regression**
                - Linear classification model
                - Fast inference
                - Interpretable coefficients
                """
            )
            if "logreg_test_auc" in rep:
                st.metric("Test AUC", f"{rep['logreg_test_auc']:.4f}")

        with col3:
            st.markdown(
                """
                **Neural Network**
                - Deep learning model
                - Captures non-linear patterns
                - Higher computational cost
                """
            )
            if "ann_test_auc" in rep:
                st.metric("Test AUC", f"{rep['ann_test_auc']:.4f}")

        st.divider()
        st.markdown("#### Training Metrics Comparison")

        metrics_data = []
        for model_type, prefix in [("Random Forest", "rf"), ("Logistic Regression", "logreg"), ("Neural Network", "ann")]:
            if f"{prefix}_train" in rep:
                train_metrics = rep[f"{prefix}_train"]
                test_auc = rep.get(f"{prefix}_test_auc", 0)
                metrics_data.append(
                    {
                        "Model": model_type,
                        "Train AUC": f"{train_metrics.get('auc', 0):.4f}",
                        "Test AUC": f"{test_auc:.4f}",
                        "Train Accuracy": f"{train_metrics.get('acc', 0):.4f}",
                        "Train F1": f"{train_metrics.get('f1', 0):.4f}",
                    }
                )

        if metrics_data:
            metrics_df = pd.DataFrame(metrics_data)
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("#### Clinical Features")
        st.markdown(
            """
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
            """
        )
    else:
        st.info("Training report not found. Generate it by training models.")
