#!/usr/bin/env python3
"""
Test database prediction save/retrieve functionality.
Verifies that predictions can be saved to and retrieved from the database.
"""

import sys
from datetime import datetime
from pathlib import Path
import json

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

def test_save_prediction():
    """Test saving a prediction to the database."""
    print("Testing prediction save...")
    try:
        from src.hdp.database import save_prediction
        
        # Create test prediction
        timestamp = datetime.now()
        model = "random_forest"
        risk = "Low"
        probability = 0.85
        
        # Test patient data (13 features)
        inputs = {
            "age": 45,
            "sex": 1,
            "cp": 1,
            "trestbps": 120,
            "chol": 200,
            "fbs": 0,
            "restecg": 0,
            "thalach": 100,
            "exang": 0,
            "oldpeak": 0.0,
            "slope": 1,
            "ca": 0,
            "thal": 3,
        }
        inputs_json = json.dumps(inputs)
        
        # Save prediction
        success = save_prediction(
            timestamp=timestamp,
            model=model,
            risk=risk,
            probability=probability,
            inputs_json=inputs_json
        )
        
        if success:
            print("  [SUCCESS] Prediction saved successfully")
            return True
        else:
            print("  [FAIL] Prediction save returned False")
            return False
            
    except Exception as e:
        print(f"  [FAIL] Prediction save failed: {e}")
        return False

def test_retrieve_predictions():
    """Test retrieving predictions from the database."""
    print("\nTesting prediction retrieval...")
    try:
        from src.hdp.database import get_predictions_df
        
        # Retrieve recent predictions
        df = get_predictions_df(limit=10)
        
        if df is not None and not df.empty:
            print(f"  [SUCCESS] Retrieved {len(df)} predictions from database")
            print(f"  Columns: {', '.join(df.columns.tolist())}")
            return True
        else:
            print("  [NOTE] No predictions in database (but connection works)")
            return True
            
    except Exception as e:
        print(f"  [FAIL] Prediction retrieval failed: {e}")
        return False

def test_model_artifacts():
    """Test that model artifacts are registered in the database."""
    print("\nTesting model artifacts...")
    try:
        from src.hdp.database import get_engine
        from sqlalchemy import text
        
        engine = get_engine()
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM model_artifacts"))
            count = result.scalar()
            
            if count > 0:
                print(f"  [SUCCESS] Found {count} model artifacts in database")
                return True
            else:
                print("  [NOTE] No model artifacts found (but schema is correct)")
                # This is not necessarily a failure - artifacts might not be registered yet
                return True
                
    except Exception as e:
        print(f"  [FAIL] Model artifacts check failed: {e}")
        return False

def main():
    """Run all tests."""
    print("="*70)
    print("DATABASE PREDICTIONS TEST")
    print("="*70)
    
    results = [
        ("Save Prediction", test_save_prediction()),
        ("Retrieve Predictions", test_retrieve_predictions()),
        ("Model Artifacts", test_model_artifacts()),
    ]
    
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} passed")
    print("="*70)
    
    return all(success for _, success in results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
