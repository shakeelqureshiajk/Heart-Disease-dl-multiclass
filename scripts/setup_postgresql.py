"""PostgreSQL Database Setup and Initialization Script"""

import sys
import os
from pathlib import Path

# Add project root to path (setup_postgresql.py is in scripts/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.hdp.database import (
    get_engine, test_connection, create_normalized_tables,
    table_exists, get_db_type
)
from src.hdp.config import DATABASE_URL
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)


def setup_postgresql():
    """Main setup function"""
    
    print_header("Heart Disease Prediction using Deep Learning with Multi-Class Classification")
    print_header("Database Setup")
    
    print(f"\n[DATABASE] Configuration:")
    print(f"   Type: {get_db_type()}")
    print(f"   URL: {DATABASE_URL.split('@')[0]}@***" if '@' in DATABASE_URL else DATABASE_URL)
    
    # Step 1: Test Connection
    print_header("Step 1: Testing Connection")
    if not test_connection():
        print("\n[ERROR] CONNECTION FAILED!")
        print("\nSetup Instructions:")
        print("   1. Check PostgreSQL is installed and running")
        print("   2. Update .env file with correct credentials:")
        print("      DATABASE_URL=postgresql://hdp_user:hdp_pass@localhost:5432/hdp")
        print("   3. Make sure database 'hdp' exists and user 'hdp_user' is created")
        print("   4. Run: pip install psycopg2-binary")
        return False
    
    print("[SUCCESS] Connection successful!")
    
    # Step 2: Create Tables
    print_header("Step 2: Creating Database Tables")
    try:
        create_normalized_tables()
        print("[SUCCESS] Tables created successfully!")
    except Exception as e:
        print(f"[ERROR] Error creating tables: {e}")
        return False
    
    # Step 3: Verify Tables
    print_header("Step 3: Verifying Tables")
    tables = ["model_artifacts", "model_metrics", "patient_inputs", "predictions"]
    all_exist = True
    for table in tables:
        exists = table_exists(table)
        status = "[SUCCESS]" if exists else "[ERROR]"
        print(f"   {status} {table}")
        if not exists:
            all_exist = False
    
    if not all_exist:
        print("\n[WARNING] Some tables not created!")
        return False
    
    # Step 4: Show Database Info
    print_header("Database Schema Summary")
    print("""
     model_artifacts
       - Stores trained model files and metadata
       - Columns: version (PK), preprocessor_path, model_path, model_type, trained_at
    
     model_metrics
       - Stores model performance metrics
       - Columns: id (PK), version (FK), auc, accuracy, f1_score, test_auc, etc.
    
     patient_inputs
       - Stores patient clinical data (13 features)
       - Columns: id (PK), age, sex, cp, trestbps, chol, fbs, restecg, thalach, etc.
    
     predictions
       - Stores prediction results and risk bands
       - Columns: id (PK), patient_input_id (FK), model_version (FK), 
                 probability, risk_band, created_at
    """)
    
    # Step 5: Next Steps
    print_header("[SUCCESS] Setup Complete!")
    print("""
    Next Steps:
    1. Run training script:
       python -m src.hdp.train
    
    2. Start Streamlit application:
       streamlit run app/streamlit_app.py
    
    3. Monitor database:
       psql -d heart_prediction_db -U postgres
       SELECT * FROM model_artifacts;
       SELECT * FROM patient_inputs;
       SELECT * FROM predictions;
    """)
    
    return True


if __name__ == "__main__":
    print("\n[INFO] PostgreSQL Database Setup for Heart Disease Prediction using Deep Learning\n")
    
    try:
        success = setup_postgresql()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
