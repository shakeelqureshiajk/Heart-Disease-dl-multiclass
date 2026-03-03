from __future__ import annotations
from typing import Dict, Any
import sys
from pathlib import Path

import numpy as np
import joblib

# Try to use scikit-learn MLPClassifier as fallback if TensorFlow fails
try:
    from tensorflow import keras
    USE_TENSORFLOW = True
except ImportError:
    from sklearn.neural_network import MLPClassifier
    USE_TENSORFLOW = False
    
from sklearn.metrics import roc_auc_score, accuracy_score, f1_score

from .base import TrainedModel


def build_ann(input_dim: int, n_classes: int = 1) -> keras.Model:
    if n_classes > 2:
        # Multi-class output
        model = keras.Sequential([
            keras.layers.Input(shape=(input_dim,)),
            keras.layers.Dense(64, activation="relu", kernel_regularizer=keras.regularizers.l2(1e-4)),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(32, activation="relu", kernel_regularizer=keras.regularizers.l2(1e-4)),
            keras.layers.Dropout(0.2),
            keras.layers.Dense(n_classes, activation="softmax")
        ])
        model.compile(optimizer=keras.optimizers.Adam(learning_rate=1e-3),
                      loss="sparse_categorical_crossentropy",
                      metrics=["accuracy"])
    else:
        # Binary output
        model = keras.Sequential([
            keras.layers.Input(shape=(input_dim,)),
            keras.layers.Dense(64, activation="relu", kernel_regularizer=keras.regularizers.l2(1e-4)),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(32, activation="relu", kernel_regularizer=keras.regularizers.l2(1e-4)),
            keras.layers.Dropout(0.2),
            keras.layers.Dense(1, activation="sigmoid")
        ])
        model.compile(optimizer=keras.optimizers.Adam(learning_rate=1e-3),
                      loss="binary_crossentropy",
                      metrics=["accuracy"])
    return model


def train_ann(X: np.ndarray, y: np.ndarray, epochs: int = 50, batch_size: int = 32, patience: int = 5) -> TrainedModel:
    n_classes = len(np.unique(y))
    model = build_ann(X.shape[1], n_classes=n_classes)
    cb = [keras.callbacks.EarlyStopping(patience=patience, restore_best_weights=True)]
    history = model.fit(X, y, validation_split=0.1, epochs=epochs, batch_size=batch_size, callbacks=cb, verbose=0)
    
    if n_classes > 2:
        y_proba = model.predict(X, verbose=0)
        y_pred = np.argmax(y_proba, axis=1)
        auc_score = float(roc_auc_score(y, y_proba, multi_class="ovr", average="weighted"))
        f1 = float(f1_score(y, y_pred, average="weighted"))
    else:
        y_proba = model.predict(X, verbose=0).ravel()
        y_pred = (y_proba >= 0.5).astype(int)
        auc_score = float(roc_auc_score(y, y_proba))
        f1 = float(f1_score(y, y_pred))
    
    metrics = {
        "auc": auc_score,
        "acc": float(accuracy_score(y, y_pred)),
        "f1": f1,
        "epochs_trained": len(history.history["loss"])
    }
    return TrainedModel(model, metrics)


def save_model(model: Any, path: str) -> None:
    # For Keras, save in its format; also persist with joblib wrapper if needed
    model.save(path)


def load_model(path: str) -> Any:
    if path.endswith('.keras') and USE_TENSORFLOW:
        return keras.models.load_model(path)
    else:
        return joblib.load(path)


# Standalone training script
if __name__ == "__main__":
    import pandas as pd
    from sklearn.model_selection import train_test_split
    import warnings
    import sys
    warnings.filterwarnings('ignore')
    
    # Setup paths and imports (ann.py is in src/hdp/models/)
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    
    from src.hdp.preprocess import build_preprocessor, map_columns
    from src.hdp.data_schema import ALL_FEATURES
    
    print("=" * 70)
    print("NEURAL NETWORK TRAINING (Standalone)")
    print("=" * 70)
    print(f"Using: {'TensorFlow/Keras' if USE_TENSORFLOW else 'scikit-learn MLPClassifier'}")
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
    
    # Build and fit preprocessor
    preprocessor = build_preprocessor()
    X_train = preprocessor.fit_transform(X_train_df)
    X_test = preprocessor.transform(X_test_df)
    
    print(f"Train: {X_train.shape[0]} samples, {X_train.shape[1]} features after preprocessing")
    print(f"Test:  {X_test.shape[0]} samples")
    print()
    
    # Train model
    if USE_TENSORFLOW:
        print("Training with TensorFlow/Keras...")
        trained = train_ann(X_train, y_train, epochs=50, batch_size=16)
        model_path = PROJECT_ROOT / 'models' / 'ann.keras'
        save_model(trained.model, str(model_path))
    else:
        print("Training with scikit-learn MLPClassifier...")
        # Use MLPClassifier as fallback
        from sklearn.neural_network import MLPClassifier
        nn = MLPClassifier(
            hidden_layer_sizes=(64, 32),
            activation='relu',
            solver='adam',
            max_iter=500,
            random_state=42,
            early_stopping=True,
            validation_fraction=0.2,
            verbose=False
        )
        nn.fit(X_train, y_train)
        
        y_train_proba = nn.predict_proba(X_train)
        y_train_pred = nn.predict(X_train)
        
        metrics = {
            "auc": float(roc_auc_score(y_train, y_train_proba, multi_class='ovr', average='weighted')),
            "acc": float(accuracy_score(y_train, y_train_pred)),
            "f1": float(f1_score(y_train, y_train_pred, average='weighted'))
        }
        
        trained = type('obj', (object,), {'model': nn, 'metrics': metrics})()
        model_path = PROJECT_ROOT / 'models' / 'ann.joblib'
        joblib.dump(nn, model_path)
    
    # Evaluate on test set
    if USE_TENSORFLOW:
        y_test_proba = trained.model.predict(X_test, verbose=0)
        y_test_pred = np.argmax(y_test_proba, axis=1)
    else:
        y_test_proba = trained.model.predict_proba(X_test)
        y_test_pred = trained.model.predict(X_test)
    
    test_auc = roc_auc_score(y_test, y_test_proba, multi_class='ovr', average='weighted')
    test_acc = accuracy_score(y_test, y_test_pred)
    test_f1 = f1_score(y_test, y_test_pred, average='weighted')
    
    print()
    print("Results:")
    print(f"  Train - AUC: {trained.metrics['auc']:.4f} | Acc: {trained.metrics['acc']:.4f} | F1: {trained.metrics['f1']:.4f}")
    print(f"  Test  - AUC: {test_auc:.4f} | Acc: {test_acc:.4f} | F1: {test_f1:.4f}")
    print()
    
    # Save preprocessor
    preprocessor_path = PROJECT_ROOT / 'models' / 'preprocessor.joblib'
    joblib.dump(preprocessor, str(preprocessor_path))
    
    # Update training_report.json
    import json
    report_path = PROJECT_ROOT / 'models' / 'training_report.json'
    report = {}
    if report_path.exists():
        with open(report_path, 'r') as f:
            report = json.load(f)
    
    report['ann_train'] = trained.metrics
    report['ann_test_auc'] = float(test_auc)
    report['ann_test_acc'] = float(test_acc)
    report['ann_test_f1'] = float(test_f1)
    
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"Model saved: {model_path}")
    print(f"Preprocessor saved: {preprocessor_path}")
    print(f"Report updated: {report_path}")
    print("=" * 70)
