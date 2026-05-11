"""
PDF report generation for heart disease predictions.
Creates professional clinical reports with predictions, charts, and recommendations.
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
import io

try:
    # Defer heavy reportlab imports until runtime to avoid import-time failures
    from reportlab.lib.colors import HexColor, white, black
    _REPORTLAB_AVAILABLE = True
except Exception:
    _REPORTLAB_AVAILABLE = False


# Color scheme matching the app
COLORS = {
    "primary": "#0066cc",
    "success": "#27ae60",
    "warning": "#f39c12",
    "danger": "#e74c3c",
}

RISK_COLORS = {
    "Low": COLORS["success"],
    "Medium": COLORS["warning"],
    "High": COLORS["danger"],
}


def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to RGB tuple for reportlab."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def generate_pdf_report(
    prediction_result: Dict[str, Any],
    patient_inputs: Dict[str, Any],
    model_name: str,
    feature_labels: Dict[str, str],
    risk_steps: Dict[str, str],
    output_path: Optional[str] = None,
) -> bytes:
    """
    Generate a professional PDF report for a heart disease prediction.
    
    Args:
        prediction_result: Dictionary with 'risk', 'probability', 'probas' keys
        patient_inputs: Dictionary of patient clinical parameters
        model_name: Name of the model used (e.g., 'random_forest')
        feature_labels: Dictionary mapping feature codes to human-readable labels
        risk_steps: Dictionary of risk level recommendations
        output_path: Optional file path to save PDF (if None, returns bytes)
    
    Returns:
        PDF bytes if output_path is None, otherwise None
    """
    
    if not _REPORTLAB_AVAILABLE:
        raise ImportError("reportlab library is required to generate PDF reports. Install reportlab and try again.")

    # Local imports (lazy) to avoid import-time dependency failures
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    # Create PDF buffer
    pdf_buffer = io.BytesIO()

    # Create PDF document
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    # Get styles
    styles = getSampleStyleSheet()

    # Define custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=24,
        textColor=HexColor(COLORS["primary"]),
        spaceAfter=6,
        fontName="Helvetica-Bold",
        alignment=1,  # Center
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=HexColor(COLORS["primary"]),
        spaceAfter=8,
        spaceBefore=12,
        fontName="Helvetica-Bold",
    )

    normal_style = ParagraphStyle(
        "CustomNormal",
        parent=styles["Normal"],
        fontSize=11,
        leading=14,
        textColor=black,
    )

    # Build story (document content)
    story = []

    # Header
    story.append(Paragraph("HEART DISEASE RISK ASSESSMENT", title_style))
    story.append(Paragraph("Clinical Prediction Report", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    # Report metadata
    timestamp = datetime.now().strftime("%Y-%m-%d %I:%M %p")
    metadata_text = f"""
    <b>Report Generated:</b> {timestamp}<br/>
    <b>Model:</b> {_format_model_name(model_name)}<br/>
    <b>Status:</b> For Clinical Reference Only - Not a Diagnosis
    """
    story.append(Paragraph(metadata_text, normal_style))
    story.append(Spacer(1, 0.3 * inch))

    # Risk Assessment Section
    story.append(Paragraph("RISK ASSESSMENT RESULT", heading_style))

    risk = prediction_result.get("risk", "Unknown")
    probability = prediction_result.get("probability", 0.0)
    risk_color = RISK_COLORS.get(risk, COLORS["primary"])

    # Create risk result box
    risk_text = f"""
    <b>Predicted Risk Level:</b> <font color="{risk_color}"><b>{risk}</b></font><br/>
    <b>Confidence:</b> {probability:.1%}<br/>
    """

    risk_para = Paragraph(risk_text, normal_style)
    story.append(risk_para)
    story.append(Spacer(1, 0.15 * inch))

    # Clinical recommendation
    recommendation = risk_steps.get(risk, "Consult with a healthcare provider.")
    rec_style = ParagraphStyle(
        "Recommendation",
        parent=normal_style,
        leftIndent=20,
        borderPadding=10,
        borderRadius=5,
        backColor=HexColor(risk_color + "20"),  # Light background
    )
    story.append(Paragraph(f"<b>Recommendation:</b> {recommendation}", rec_style))
    story.append(Spacer(1, 0.2 * inch))

    # Class probabilities if available
    if isinstance(prediction_result.get("probas"), dict) and prediction_result["probas"]:
        story.append(Paragraph("CLASS PROBABILITIES", heading_style))

        prob_data = [["Risk Level", "Probability"]]
        for risk_level in ["Low", "Medium", "High"]:
            if risk_level in prediction_result["probas"]:
                prob = prediction_result["probas"][risk_level]
                prob_data.append([risk_level, f"{prob:.1%}"])

        if len(prob_data) > 1:
            prob_table = Table(prob_data, colWidths=[2.5 * inch, 1.5 * inch])
            prob_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HexColor(COLORS["primary"])),
                ("TEXTCOLOR", (0, 0), (-1, 0), white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 11),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), HexColor("#f8fafb")),
                ("GRID", (0, 0), (-1, -1), 1, HexColor(COLORS["primary"])),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, HexColor("#f0f4f8")]),
            ]))
            story.append(prob_table)
            story.append(Spacer(1, 0.2 * inch))

    # Patient Data Section
    story.append(Paragraph("PATIENT DATA SUMMARY", heading_style))

    # Organize inputs into categories
    categories = {
        "Demographics": ["age", "sex"],
        "Vital Signs": ["trestbps", "thalach"],
        "Laboratory": ["chol", "fbs"],
        "Clinical": ["cp", "exang", "oldpeak"],
        "Diagnostic": ["restecg", "slope", "ca", "thal"],
    }

    for category, fields in categories.items():
        category_data = [[category, ""]]
        has_data = False

        for field in fields:
            if field in patient_inputs:
                label = feature_labels.get(field, field)
                value = patient_inputs[field]

                # Format value
                if value is None:
                    formatted_value = "Not provided"
                elif isinstance(value, float):
                    formatted_value = f"{value:.2f}"
                else:
                    formatted_value = str(value)

                category_data.append([label, formatted_value])
                has_data = True

        if has_data:
            cat_table = Table(category_data, colWidths=[2.5 * inch, 1.5 * inch])
            cat_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HexColor(COLORS["primary"])),
                ("TEXTCOLOR", (0, 0), (-1, 0), white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#e0e4e8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, HexColor("#f8fafb")]),
            ]))
            story.append(cat_table)
            story.append(Spacer(1, 0.1 * inch))

    story.append(Spacer(1, 0.2 * inch))

    # Footer section
    story.append(Spacer(1, 0.1 * inch))
    footer_text = """
    <b>Disclaimer:</b> This report is for clinical reference only and should not be used as a sole basis for 
    medical decisions. Always consult with qualified healthcare professionals for diagnosis and treatment. 
    The predictions are generated by machine learning models trained on historical data and are subject to 
    limitations and uncertainties.
    """
    story.append(Paragraph(footer_text, ParagraphStyle(
        "Footer",
        parent=normal_style,
        fontSize=9,
        textColor=HexColor("#718096"),
        leftIndent=10,
        borderPadding=10,
        borderRadius=3,
        backColor=HexColor("#f0f4f8"),
    )))

    # Build PDF
    doc.build(story)

    # Get PDF bytes
    pdf_bytes = pdf_buffer.getvalue()

    # Save to file if path provided
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(pdf_bytes)
        return None

    return pdf_bytes


def _format_model_name(model_code: str) -> str:
    """Convert model code to readable name."""
    model_names = {
        "random_forest": "Random Forest Classifier",
        "logreg": "Logistic Regression",
        "ann": "Artificial Neural Network",
    }
    return model_names.get(model_code, model_code.title())
