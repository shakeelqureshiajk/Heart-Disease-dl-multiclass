#!/usr/bin/env python3
"""
Test database module connectivity and schema.
Verifies that the database connection works and all required tables exist.
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        from src.hdp.database import (
            get_engine,
            create_normalized_tables,
            table_exists,
            save_prediction,
            get_predictions_df,
        )
        print("  [SUCCESS] All database modules imported successfully")
        return True
    except ImportError as e:
        print(f"  [FAIL] Import error: {e}")
        return False

def test_connection():
    """Test database connection."""
    print("\nTesting database connection...")
    try:
        from src.hdp.database import get_engine
        from src.hdp.config import DATABASE_URL
        from sqlalchemy import text
        
        print(f"  Database URL: {DATABASE_URL[:50]}...")
        engine = get_engine()
        
        # Try to connect
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("  [SUCCESS] Connection successful")
        return True
    except Exception as e:
        print(f"  [FAIL] Connection failed: {e}")
        return False

def test_tables():
    """Test that all required tables exist."""
    print("\nTesting database tables...")
    try:
        from src.hdp.database import create_normalized_tables, table_exists
        
        # Ensure tables exist
        create_normalized_tables()
        
        required_tables = [
            "patient_inputs",
            "model_artifacts",
            "model_metrics",
            "predictions",
        ]
        
        all_exist = True
        for table in required_tables:
            exists = table_exists(table)
            status = "[SUCCESS]" if exists else "[FAIL]"
            print(f"  {status} {table}")
            all_exist = all_exist and exists
        
        return all_exist
    except Exception as e:
        print(f"  [FAIL] Table verification failed: {e}")
        return False

def main():
    """Run all tests."""
    print("="*70)
    print("DATABASE MODULE TEST")
    print("="*70)
    
    results = [
        ("Imports", test_imports()),
        ("Connection", test_connection()),
        ("Tables", test_tables()),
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
