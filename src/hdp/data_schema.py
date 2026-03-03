from typing import List, Dict

# Map your CSV column names to standardized feature names used internally
# Using original column names for consistency with the dataset
DEFAULT_COLUMN_MAP: Dict[str, str] = {
    "age": "age",
    "sex": "sex",
    "cp": "cp",
    "trestbps": "trestbps",
    "chol": "chol",
    "fbs": "fbs",
    "restecg": "restecg",
    "thalach": "thalach",
    "exang": "exang",
    "oldpeak": "oldpeak",
    "slope": "slope",
    "ca": "ca",
    "thal": "thal",
    # Target column example (adjust to your dataset)
    "target": "target"
}

NUMERIC_FEATURES: List[str] = [
    "age", "trestbps", "chol", "thalach", "oldpeak", "ca"
]

CATEGORICAL_FEATURES: List[str] = [
    "sex", "cp", "fbs", "restecg", "exang", "slope", "thal"
]

ALL_FEATURES: List[str] = NUMERIC_FEATURES + CATEGORICAL_FEATURES

TARGET_NAME = "target"
