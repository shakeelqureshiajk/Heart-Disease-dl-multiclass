"""History and analytics tab for the Streamlit heart disease app."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from app.ui_components import COLORS


def _load_history_dataframe(db_ready: bool, db_engine: Any) -> pd.DataFrame:
    history_df_view = pd.DataFrame()

    if db_ready and db_engine is not None:
        try:
            from src.hdp.database import get_predictions_df

            history_df_view = get_predictions_df(limit=200)
        except Exception:
            history_df_view = pd.DataFrame()

    if history_df_view.empty:
        history_path = Path("reports/prediction_history.csv")
        if history_path.exists():
            try:
                history_df_view = pd.read_csv(history_path)
            except Exception:
                history_df_view = pd.DataFrame()

    return history_df_view


def render_history_tab(db_ready: bool, db_engine: Any) -> None:
    """Render the prediction history and analytics tab."""
    st.markdown("### Prediction History & Analytics")
    st.markdown("View past predictions and track risk trends over time.")

    history_df_view = _load_history_dataframe(db_ready, db_engine)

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
            "ann": "Neural Network",
        }
        df_display["Model"] = df_display["model"].map(model_name_map).fillna(df_display["model"])
        df_display["Risk"] = df_display["risk"]
        df_display["Confidence"] = df_display["probability"].apply(lambda p: f"{p:.1%}")
        df_display["Date"] = df_display["timestamp"].dt.strftime("%Y-%m-%d %H:%M")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Predictions", len(history_df_view))
        with col2:
            low_count = (history_df_view["risk"] == "Low").sum()
            st.metric("Low Risk", low_count, f"{100 * low_count / len(history_df_view):.0f}%")
        with col3:
            med_count = (history_df_view["risk"] == "Medium").sum()
            st.metric("Medium Risk", med_count, f"{100 * med_count / len(history_df_view):.0f}%")
        with col4:
            high_count = (history_df_view["risk"] == "High").sum()
            st.metric("High Risk", high_count, f"{100 * high_count / len(history_df_view):.0f}%")

        st.divider()
        st.markdown("#### Recent Predictions")
        st.dataframe(
            df_display[["Date", "Model", "Risk", "Confidence"]],
            use_container_width=True,
            hide_index=True,
        )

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
                fig_trend.update_traces(marker=dict(size=10, line=dict(width=1, color="white")))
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
