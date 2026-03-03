"""Test script to verify model predictions."""

import sys
from pathlib import Path
import pandas as pd

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.hdp.inference import load_artifacts, predict_one

print("=" * 70)
print("MODEL PREDICTION TEST")
print("=" * 70)

# Load test data
sample_path = PROJECT_ROOT / "data" / "raw" / "heart_sample.csv"
sample_df = pd.read_csv(sample_path)

# Get input features (exclude target columns)
input_features = [col for col in sample_df.columns if col not in ['num', 'risk_code', 'risk']]
test_patient = sample_df[input_features].iloc[0].to_dict()

print(f"\nTest Patient Data:")
print("-" * 70)
for feature, value in test_patient.items():
    print(f"  {feature:15s}: {value}")

print("\n" + "-" * 70)
print("Testing all 3 models...\n")

models = ["random_forest", "logreg", "ann"]

for model_name in models:
    print(f"[{model_name.upper()}]")
    print("-" * 70)
    
    try:
        # Load model artifacts
        artifacts = load_artifacts(model_name=model_name)
        
        # Make prediction
        result = predict_one(test_patient, artifacts)
        
        # Display results
        risk = result.get("risk", "Unknown")
        probability = result.get("probability", 0.0)
        
        print(f"  Risk Classification: {risk}")
        print(f"  Confidence: {probability:.1%}")
        
        # Show class probabilities
        probas = result.get("probas", {})
        if probas:
            print(f"  Class Probabilities:")
            for class_name, prob in sorted(probas.items(), key=lambda x: x[1], reverse=True):
                bar = "█" * int(prob * 30)
                print(f"    {class_name:10s}: {prob:.1%} {bar}")
        
        print()
        
    except Exception as e:
        print(f"  [ERROR] {e}\n")

print("=" * 70)
print("[SUCCESS] TESTING COMPLETE!")
print("=" * 70)
