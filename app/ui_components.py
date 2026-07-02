"""
Reusable UI components for the Streamlit heart disease prediction app.
Provides styling helpers, risk visualizations, and form building utilities.
"""

from typing import Any, Dict, List
import pandas as pd


# Healthcare-inspired color scheme
COLORS = {
    "primary": "#0066cc",      # Clinical blue
    "success": "#27ae60",      # Healthcare green
    "warning": "#f39c12",      # Amber
    "danger": "#e74c3c",       # Medical red
    "light_bg": "#f8fafb",     # Light neutral
    "card_bg": "#ffffff",      # White
    "border": "#e0e4e8",       # Light border
    "text": "#1a202c",         # Dark text
    "text_muted": "#718096",   # Muted text
}

RISK_COLORS = {
    "Low": COLORS["success"],
    "Medium": COLORS["warning"],
    "High": COLORS["danger"],
}

RISK_ICONS = {
    "Low": "✓",
    "Medium": "⚠",
    "High": "⚫",
}


def get_professional_theme() -> str:
    """Return professional healthcare-themed CSS for the app."""
    return f"""
    <style>
    :root {{
        --primary: {COLORS["primary"]};
        --success: {COLORS["success"]};
        --warning: {COLORS["warning"]};
        --danger: {COLORS["danger"]};
        --light-bg: {COLORS["light_bg"]};
        --card-bg: {COLORS["card_bg"]};
        --border: {COLORS["border"]};
        --text: {COLORS["text"]};
        --text-muted: {COLORS["text_muted"]};
    }}

    /* Main layout */
    .main {{
        background: var(--light-bg);
    }}

    /* Typography */
    h1 {{
        color: var(--text);
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }}

    h2 {{
        color: var(--text);
        font-size: 1.8rem;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
    }}

    h3 {{
        color: var(--text);
        font-size: 1.3rem;
        font-weight: 600;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }}

    /* Professional card styling */
    .card {{
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        transition: all 0.3s ease;
    }}

    .card:hover {{
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }}

    .card-title {{
        font-weight: 700;
        color: var(--text);
        margin-bottom: 1rem;
        font-size: 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}

    .card-subtitle {{
        font-weight: 500;
        color: var(--text-muted);
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }}

    /* Section styling */
    .section {{
        margin-bottom: 2rem;
    }}

    .section-header {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1.5rem;
        padding-bottom: 1rem;
        border-bottom: 2px solid var(--border);
    }}

    .section-header h3 {{
        margin: 0;
        font-size: 1.25rem;
    }}

    .section-icon {{
        font-size: 1.5rem;
    }}

    /* Badge styling */
    .badge {{
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 1rem;
        letter-spacing: 0.3px;
        transition: all 0.2s ease;
    }}

    .badge-low {{
        background-color: rgba({COLORS["success"].replace("#", "").strip()[:2]}, 
                               {COLORS["success"].replace("#", "").strip()[2:4]}, 
                               {COLORS["success"].replace("#", "").strip()[4:6]}, 0.15);
        color: {COLORS["success"]};
        border: 1px solid {COLORS["success"]};
    }}

    .badge-medium {{
        background-color: rgba({COLORS["warning"].replace("#", "").strip()[:2]}, 
                               {COLORS["warning"].replace("#", "").strip()[2:4]}, 
                               {COLORS["warning"].replace("#", "").strip()[4:6]}, 0.15);
        color: {COLORS["warning"]};
        border: 1px solid {COLORS["warning"]};
    }}

    .badge-high {{
        background-color: rgba({COLORS["danger"].replace("#", "").strip()[:2]}, 
                               {COLORS["danger"].replace("#", "").strip()[2:4]}, 
                               {COLORS["danger"].replace("#", "").strip()[4:6]}, 0.15);
        color: {COLORS["danger"]};
        border: 1px solid {COLORS["danger"]};
    }}

    /* Risk result card */
    .risk-result-card {{
        background: linear-gradient(135deg, var(--card-bg) 0%, rgba(0, 102, 204, 0.05) 100%);
        border: 2px solid var(--primary);
        border-radius: 16px;
        padding: 2rem;
        margin: 1.5rem 0;
        text-align: center;
    }}

    .risk-result-label {{
        font-size: 0.9rem;
        color: var(--text-muted);
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.5rem;
    }}

    .risk-result-value {{
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }}

    .risk-result-confidence {{
        font-size: 1.1rem;
        color: var(--text-muted);
    }}

    /* Form input styling */
    .form-section {{
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }}

    .form-field-label {{
        font-weight: 600;
        color: var(--text);
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}

    .form-field-help {{
        font-size: 0.85rem;
        color: var(--text-muted);
        margin-top: 0.25rem;
        font-style: italic;
    }}

    /* Progress indicator */
    .progress-bar {{
        background: var(--border);
        height: 4px;
        border-radius: 2px;
        overflow: hidden;
        margin-bottom: 1rem;
    }}

    .progress-fill {{
        background: linear-gradient(90deg, var(--primary), var(--success));
        height: 100%;
        transition: width 0.3s ease;
    }}

    /* Recommendation box */
    .recommendation-box {{
        background: rgba({COLORS["success"].replace("#", "").strip()[:2]}, 
                         {COLORS["success"].replace("#", "").strip()[2:4]}, 
                         {COLORS["success"].replace("#", "").strip()[4:6]}, 0.1);
        border-left: 4px solid {COLORS["success"]};
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }}

    .recommendation-box strong {{
        color: {COLORS["success"]};
    }}

    /* Metrics display */
    .metric-card {{
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }}

    .metric-value {{
        font-size: 1.8rem;
        font-weight: 700;
        color: var(--primary);
    }}

    .metric-label {{
        font-size: 0.85rem;
        color: var(--text-muted);
        margin-top: 0.25rem;
        font-weight: 500;
    }}

    /* Divider */
    hr {{
        border: none;
        border-top: 1px solid var(--border);
        margin: 2rem 0;
    }}

    /* Sidebar styling */
    [data-testid="collapsedControl"] {{
        background: var(--card-bg);
        border: 1px solid var(--border);
    }}

    /* Button styling */
    .stButton > button {{
        background: var(--primary);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s ease;
    }}

    .stButton > button[kind="secondary"],
    button[data-testid="baseButton-secondaryFormSubmit"],
    button[kind="secondaryFormSubmit"] {{
        background: var(--danger);
        color: white;
        border-color: var(--danger);
    }}

    .stButton > button:hover {{
        background: #0052a3;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0, 102, 204, 0.3);
    }}

    .stButton > button[kind="secondary"]:hover,
    button[data-testid="baseButton-secondaryFormSubmit"]:hover,
    button[kind="secondaryFormSubmit"]:hover {{
        background: #c0392b;
        box-shadow: 0 4px 12px rgba(231, 76, 60, 0.3);
    }}

    /* Data table styling */
    .dataframe {{
        border-collapse: collapse;
    }}

    .dataframe th {{
        background: var(--light-bg);
        color: var(--text);
        font-weight: 600;
        border-bottom: 2px solid var(--border);
        padding: 0.75rem;
    }}

    .dataframe td {{
        border-bottom: 1px solid var(--border);
        padding: 0.75rem;
    }}

    /* Expander styling */
    .streamlit-expanderHeader {{
        background: var(--light-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
    }}

    /* Caption and info text */
    .caption {{
        color: var(--text-muted);
        font-size: 0.85rem;
    }}

    /* Alert boxes */
    .stAlert {{
        border-radius: 8px;
        border: 1px solid;
        padding: 1rem;
    }}
    </style>
    """


def render_risk_badge(risk: str, probability: float) -> str:
    """Render a professional risk badge with icon and color."""
    color = RISK_COLORS.get(risk, COLORS["text_muted"])
    icon = RISK_ICONS.get(risk, "•")
    badge_class = f"badge-{risk.lower()}"
    return f"""
    <div class="badge {badge_class}" style="
        background-color: rgba({color.replace('#', '')}, 0.15);
        color: {color};
        border: 2px solid {color};
        padding: 1rem 1.5rem;
        border-radius: 12px;
        font-size: 1.1rem;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        gap: 0.75rem;
    ">
        <span style="font-size: 1.5rem;">{icon}</span>
        <span>{risk} Risk ({probability:.1%} Confidence)</span>
    </div>
    """


def render_risk_result_card(risk: str, probability: float) -> str:
    """Render a prominent risk result card."""
    color = RISK_COLORS.get(risk, COLORS["text_muted"])
    return f"""
    <div class="risk-result-card" style="border-color: {color}; border: 2px solid {color};">
        <div class="risk-result-label">Predicted Risk Level</div>
        <div class="risk-result-value" style="color: {color};">{risk} Risk</div>
        <div class="risk-result-confidence">Confidence: {probability:.1%}</div>
    </div>
    """


def render_form_field_group(title: str, icon: str = "📋") -> str:
    """Render a form section header."""
    return f"""
    <div class="section-header">
        <span class="section-icon">{icon}</span>
        <h3 style="margin: 0;">{title}</h3>
    </div>
    """


def render_recommendation(risk: str, recommendation_text: str) -> str:
    """Render a clinical recommendation box."""
    color = RISK_COLORS.get(risk, COLORS["success"])
    return f"""
    <div class="recommendation-box" style="border-left-color: {color}; background: rgba({color.replace('#', '')}, 0.08);">
        <strong style="color: {color};">Clinical Recommendation:</strong>
        <div style="margin-top: 0.5rem; color: var(--text);">{recommendation_text}</div>
    </div>
    """


def calculate_form_completion(inputs: Dict[str, Any]) -> float:
    """Calculate the percentage of form fields filled."""
    if not inputs:
        return 0.0
    filled = sum(1 for v in inputs.values() if v is not None)
    return (filled / len(inputs)) * 100 if inputs else 0.0


def render_progress_bar(percentage: float) -> str:
    """Render a progress bar for form completion."""
    return f"""
    <div class="progress-bar">
        <div class="progress-fill" style="width: {percentage:.0f}%;"></div>
    </div>
    <div style="text-align: right; font-size: 0.85rem; color: var(--text-muted);">
        {percentage:.0f}% Complete
    </div>
    """


def render_clinical_rationale(inputs: Dict[str, Any]) -> str:
    """Generate a human-readable clinical rationale for the prediction."""
    reasons: List[str] = []

    def _as_number(value: Any, default: float = 0.0) -> float:
        if value is None:
            return default
        if isinstance(value, bool):
            return float(int(value))
        try:
            return float(value)
        except (TypeError, ValueError):
            return default

    chol = _as_number(inputs.get("chol"))
    trestbps = _as_number(inputs.get("trestbps"))
    oldpeak = _as_number(inputs.get("oldpeak"))
    exang = _as_number(inputs.get("exang"))
    ca = _as_number(inputs.get("ca"))
    age = _as_number(inputs.get("age"))
    
    if chol > 240:
        reasons.append(f"High cholesterol ({inputs.get('chol')} mg/dL)")
    elif chol > 200:
        reasons.append(f"Elevated cholesterol ({inputs.get('chol')} mg/dL)")
    
    if trestbps > 140:
        reasons.append(f"High blood pressure ({inputs.get('trestbps')} mmHg)")
    elif trestbps > 130:
        reasons.append(f"Elevated blood pressure ({inputs.get('trestbps')} mmHg)")
    
    if oldpeak > 2.0:
        reasons.append(f"Significant ST depression ({inputs.get('oldpeak'):.1f})")
    
    if exang == 1:
        reasons.append("Exercise-induced angina detected")
    
    if ca >= 2:
        reasons.append(f"Multiple major vessels affected ({inputs.get('ca')} vessels)")
    
    if age > 65:
        reasons.append(f"Age over 65 ({inputs.get('age')} years)")
    
    if not reasons:
        return "Based on overall clinical profile within normal ranges."
    
    rationale = "**Key Contributing Factors:**\n\n"
    for i, reason in enumerate(reasons[:6], 1):
        rationale += f"{i}. {reason}\n"
    
    return rationale


