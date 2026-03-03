"""
Master training script - Train all models on merged dataset
Runs each model's standalone training
"""
import subprocess
import sys

print("=" * 70)
print("TRAINING ALL MODELS ON MERGED DATASET (920 rows)")
print("=" * 70)
print()

models = [
    ("Logistic Regression", "src.hdp.models.logreg"),
    ("Random Forest", "src.hdp.models.random_forest"),
    ("Neural Network (ANN)", "src.hdp.models.ann"),
]

for name, module in models:
    print(f"\n{'=' * 70}")
    print(f"Training {name}...")
    print('=' * 70)
    
    result = subprocess.run(
        [sys.executable, "-m", module],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}")
        sys.exit(1)

print("\n" + "=" * 70)
print("ALL MODELS TRAINED SUCCESSFULLY!")
print("=" * 70)
print("\nTrained models saved to models/ directory:")
print("  - models/logreg.joblib")
print("  - models/random_forest.joblib")
print("  - models/ann.keras (or ann.joblib)")
print("\nRun the app: streamlit run app/streamlit_app.py")
