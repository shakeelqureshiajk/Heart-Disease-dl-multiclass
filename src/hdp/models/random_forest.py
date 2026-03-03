from __future__ import annotations
from typing import Dict, Any

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, accuracy_score, f1_score

from .base import TrainedModel


def train_random_forest(X: np.ndarray, y: np.ndarray, random_state: int = 42) -> TrainedModel:
    clf = RandomForestClassifier(n_estimators=300, random_state=random_state)
    clf.fit(X, y)
    y_pred = clf.predict(X)
    
    # Handle both binary and multi-class
    n_classes = len(np.unique(y))
    if n_classes > 2:
        y_proba = clf.predict_proba(X)
        auc_score = float(roc_auc_score(y, y_proba, multi_class="ovr", average="weighted"))
    else:
        y_proba = clf.predict_proba(X)[:, 1]
        auc_score = float(roc_auc_score(y, y_proba))
    
    metrics = {
        "auc": auc_score,
        "acc": float(accuracy_score(y, y_pred)),
        "f1": float(f1_score(y, y_pred, average="weighted" if n_classes > 2 else "binary")),
    }
    return TrainedModel(clf, metrics)


def save_model(model: Any, path: str) -> None:
    joblib.dump(model, path)


def load_model(path: str) -> Any:
    return joblib.load(path)


# Standalone training script
if __name__ == "__main__":
    import pandas as pd
    from pathlib import Path
    from sklearn.model_selection import train_test_split
    import warnings
    import sys
    warnings.filterwarnings('ignore')
    
    # Setup paths and imports (random_forest.py is in src/hdp/models/)
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    
    from src.hdp.preprocess import build_preprocessor, map_columns
    from src.hdp.data_schema import ALL_FEATURES, TARGET_NAME
    
    print("=" * 70)
    print("RANDOM FOREST TRAINING (Standalone)")
    print("=" * 70)
    print()
    
    # Load data
    df = pd.read_csv(PROJECT_ROOT / 'data' / 'raw' / 'heart.csv')
    
    # Map columns and extract features
    df_mapped = map_columns(df)
    X_df = df_mapped[ALL_FEATURES]
    y = df_mapped['risk_code'].values
    
    print(f"Dataset: {X_df.shape[0]} rows, {X_df.shape[1]} features")
    print(f"Classes: {np.unique(y)}")
    print()
    
    # Split data
    X_train_df, X_test_df, y_train, y_test = train_test_split(
        X_df, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Build and fit preprocessor (includes imputation, scaling, one-hot encoding)
    preprocessor = build_preprocessor()
    X_train = preprocessor.fit_transform(X_train_df)
    X_test = preprocessor.transform(X_test_df)
    
    print(f"Train: {X_train.shape[0]} samples, {X_train.shape[1]} features after preprocessing")
    print(f"Test:  {X_test.shape[0]} samples")
    print()
    
    # Train model
    print("Training Random Forest...")
    trained = train_random_forest(X_train, y_train, random_state=42)
    
    # Evaluate on test set
    y_test_pred = trained.model.predict(X_test)
    y_test_proba = trained.model.predict_proba(X_test)
    
    n_classes = len(np.unique(y_test))
    test_auc = float(roc_auc_score(y_test, y_test_proba, multi_class='ovr', average='weighted'))
    test_acc = float(accuracy_score(y_test, y_test_pred))
    test_f1 = float(f1_score(y_test, y_test_pred, average='weighted'))
    
    print()
    print("Results:")
    print(f"  Train - AUC: {trained.metrics['auc']:.4f} | Acc: {trained.metrics['acc']:.4f} | F1: {trained.metrics['f1']:.4f}")
    print(f"  Test  - AUC: {test_auc:.4f} | Acc: {test_acc:.4f} | F1: {test_f1:.4f}")
    print()
    
    # Save model AND preprocessor
    model_path = PROJECT_ROOT / 'models' / 'random_forest.joblib'
    preprocessor_path = PROJECT_ROOT / 'models' / 'preprocessor.joblib'
    
    save_model(trained.model, str(model_path))
    joblib.dump(preprocessor, str(preprocessor_path))
    
    # Update training_report.json
    import json
    report_path = PROJECT_ROOT / 'models' / 'training_report.json'
    report = {}
    if report_path.exists():
        with open(report_path, 'r') as f:
            report = json.load(f)
    
    report['rf_train'] = trained.metrics
    report['rf_test_auc'] = float(test_auc)
    report['rf_test_acc'] = float(test_acc)
    report['rf_test_f1'] = float(test_f1)
    
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"Model saved: {model_path}")
    print(f"Preprocessor saved: {preprocessor_path}")
    print(f"Report updated: {report_path}")
    print("=" * 70)
