"""Database connection and utility functions - Production Ready."""

from sqlalchemy import create_engine, text, inspect, event
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import Pool
from typing import Optional, Dict, Any
import pandas as pd
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import configuration
try:
    from src.hdp.config import (
        DATABASE_URL,
        DATABASE_ENGINE_OPTIONS,
        is_postgres_db,
        is_local_db,
        get_db_type
    )
except ImportError:
    logger.warning("Could not import config, using defaults")
    DATABASE_URL = "sqlite:///./predictions.db"
    DATABASE_ENGINE_OPTIONS = {"echo": False}
    def is_postgres_db(): return False
    def is_local_db(): return True
    def get_db_type(): return "Unknown"


def _setup_sqlite_pragmas(dbapi_conn, connection_record):
    """Configure SQLite for better performance and reliability."""
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging
    cursor.execute("PRAGMA synchronous=NORMAL")  # Better performance
    cursor.execute("PRAGMA cache_size=5000")  # Better cache
    cursor.close()


def get_engine():
    """
    Create database engine with optimal settings.
    
    Returns:
        Engine: SQLAlchemy engine instance
        
    Raises:
        Exception: If engine creation fails
    """
    try:
        engine = create_engine(DATABASE_URL, **DATABASE_ENGINE_OPTIONS)
        
        # Configure SQLite specifics
        if is_local_db() and "sqlite" in DATABASE_URL:
            event.listen(Pool, "connect", _setup_sqlite_pragmas)
        
        logger.info(f"[SUCCESS] Database engine created: {get_db_type()}")
        return engine
    except Exception as e:
        logger.error(f"[ERROR] Failed to create database engine: {e}")
        raise


def test_connection() -> bool:
    """
    Test database connectivity.
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("[SUCCESS] Database connection test passed")
        return True
    except Exception as e:
        logger.error(f"[ERROR] Connection test failed: {e}")
        return False


def table_exists(table_name: str) -> bool:
    """
    Check if table exists in database.
    
    Args:
        table_name: Name of table to check
        
    Returns:
        bool: True if table exists, False otherwise
    """
    try:
        engine = get_engine()
        inspector = inspect(engine)
        exists = table_name in inspector.get_table_names()
        logger.info(f"Table '{table_name}' exists: {exists}")
        return exists
    except Exception as e:
        logger.error(f"[ERROR] Could not check table: {e}")
        return False


def create_normalized_tables():
    """
    Create normalized table schema with dialect-specific DDL.
    Supports SQLite, PostgreSQL, and PostgreSQL-compatible (Supabase).
    
    Tables:
    - model_artifacts: Stores trained model paths and metadata
    - model_metrics: Stores performance metrics for each model
    - patient_inputs: Stores patient clinical data (13 features)
    - predictions: Stores prediction results with foreign keys
    """
    engine = get_engine()
    
    try:
        if "sqlite" in DATABASE_URL:
            # SQLite requires separate statements
            with engine.begin() as conn:
                # 1. Create ModelArtifacts table
                conn.exec_driver_sql("""
                CREATE TABLE IF NOT EXISTS model_artifacts (
                    version INTEGER PRIMARY KEY AUTOINCREMENT,
                    preprocessor_path TEXT NOT NULL,
                    model_path TEXT NOT NULL,
                    model_type TEXT NOT NULL,
                    trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    description TEXT
                )
                """)
                
                # 2. Create ModelMetrics table
                conn.exec_driver_sql("""
                CREATE TABLE IF NOT EXISTS model_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version INTEGER NOT NULL UNIQUE,
                    model_name VARCHAR(50) NOT NULL,
                    auc REAL NOT NULL,
                    accuracy REAL NOT NULL,
                    f1_score REAL NOT NULL,
                    dataset_size INTEGER,
                    test_auc REAL,
                    test_accuracy REAL,
                    test_f1 REAL,
                    trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (version) REFERENCES model_artifacts(version) ON DELETE CASCADE
                )
                """)
                
                # 3. Create PatientInputs table
                conn.exec_driver_sql("""
                CREATE TABLE IF NOT EXISTS patient_inputs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    age INTEGER NOT NULL,
                    sex INTEGER NOT NULL,
                    cp INTEGER,
                    trestbps INTEGER,
                    chol INTEGER,
                    fbs INTEGER,
                    restecg INTEGER,
                    thalach INTEGER,
                    exang INTEGER,
                    oldpeak REAL,
                    slope INTEGER,
                    ca INTEGER,
                    thal INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)
                
                # 4. Create Predictions table
                conn.exec_driver_sql("""
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_input_id INTEGER NOT NULL,
                    model_version INTEGER NOT NULL,
                    probability REAL NOT NULL,
                    risk_band VARCHAR(20) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_input_id) REFERENCES patient_inputs(id) ON DELETE CASCADE,
                    FOREIGN KEY (model_version) REFERENCES model_artifacts(version) ON DELETE RESTRICT
                )
                """)
                
                # Create indexes for SQLite
                conn.exec_driver_sql("""
                CREATE INDEX IF NOT EXISTS idx_predictions_created 
                    ON predictions(created_at DESC)
                """)
                
                conn.exec_driver_sql("""
                CREATE INDEX IF NOT EXISTS idx_predictions_model_version 
                    ON predictions(model_version)
                """)
                
                conn.exec_driver_sql("""
                CREATE INDEX IF NOT EXISTS idx_predictions_risk_band 
                    ON predictions(risk_band)
                """)
                
                conn.exec_driver_sql("""
                CREATE INDEX IF NOT EXISTS idx_patient_created 
                    ON patient_inputs(created_at DESC)
                """)
        else:
            # PostgreSQL / Supabase - full DDL with JSONB support
            ddl = """
            CREATE TABLE IF NOT EXISTS model_artifacts (
                version BIGSERIAL PRIMARY KEY,
                preprocessor_path TEXT NOT NULL,
                model_path TEXT NOT NULL,
                model_type VARCHAR(50) NOT NULL,
                trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                description TEXT
            );
            
            CREATE TABLE IF NOT EXISTS model_metrics (
                id BIGSERIAL PRIMARY KEY,
                version BIGINT NOT NULL UNIQUE,
                model_name VARCHAR(50) NOT NULL,
                auc DOUBLE PRECISION NOT NULL,
                accuracy DOUBLE PRECISION NOT NULL,
                f1_score DOUBLE PRECISION NOT NULL,
                dataset_size INTEGER,
                test_auc DOUBLE PRECISION,
                test_accuracy DOUBLE PRECISION,
                test_f1 DOUBLE PRECISION,
                trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (version) REFERENCES model_artifacts(version) ON DELETE CASCADE
            );
            
            CREATE TABLE IF NOT EXISTS patient_inputs (
                id BIGSERIAL PRIMARY KEY,
                age INTEGER NOT NULL,
                sex INTEGER NOT NULL,
                cp INTEGER,
                trestbps INTEGER,
                chol INTEGER,
                fbs INTEGER,
                restecg INTEGER,
                thalach INTEGER,
                exang INTEGER,
                oldpeak DOUBLE PRECISION,
                slope INTEGER,
                ca INTEGER,
                thal INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS predictions (
                id BIGSERIAL PRIMARY KEY,
                patient_input_id BIGINT NOT NULL,
                model_version BIGINT NOT NULL,
                probability DOUBLE PRECISION NOT NULL,
                risk_band VARCHAR(20) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_input_id) REFERENCES patient_inputs(id) ON DELETE CASCADE,
                FOREIGN KEY (model_version) REFERENCES model_artifacts(version) ON DELETE RESTRICT
            );
            
            CREATE INDEX IF NOT EXISTS idx_predictions_created 
                ON predictions(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_predictions_model_version 
                ON predictions(model_version);
            CREATE INDEX IF NOT EXISTS idx_predictions_risk_band 
                ON predictions(risk_band);
            CREATE INDEX IF NOT EXISTS idx_patient_created 
                ON patient_inputs(created_at DESC);
            """
            
            with engine.begin() as conn:
                conn.exec_driver_sql(ddl)
        
        logger.info(f"[SUCCESS] Normalized table schema created ({get_db_type()})")
    except Exception as e:
        logger.error(f"[ERROR] Failed to create database tables: {e}")
        raise


def save_prediction(
    timestamp: datetime,
    model: str,
    risk: str,
    probability: float,
    inputs_json: str
) -> bool:
    """
    Save prediction to database.
    
    Args:
        timestamp: When prediction was made
        model: Model used (random_forest, logreg, ann)
        risk: Risk category (Low, Medium, High)
        probability: Confidence score (0.0-1.0)
        inputs_json: Patient data as JSON string
        
    Returns:
        bool: True if saved successfully, False otherwise
    """
    engine = get_engine()
    
    try:
        # Parse JSON to extract individual fields
        inputs = json.loads(inputs_json) if isinstance(inputs_json, str) else inputs_json
        
        with engine.begin() as conn:
            # 1. Insert into patient_inputs table
            if "sqlite" in DATABASE_URL:
                insert_patient = text("""
                INSERT INTO patient_inputs 
                (age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, created_at)
                VALUES (:age, :sex, :cp, :trestbps, :chol, :fbs, :restecg, :thalach, :exang, :oldpeak, :slope, :ca, :thal, :created_at)
                """)
                conn.execute(insert_patient, {
                    "age": inputs.get("age"),
                    "sex": inputs.get("sex"),
                    "cp": inputs.get("cp"),
                    "trestbps": inputs.get("trestbps"),
                    "chol": inputs.get("chol"),
                    "fbs": inputs.get("fbs"),
                    "restecg": inputs.get("restecg"),
                    "thalach": inputs.get("thalach"),
                    "exang": inputs.get("exang"),
                    "oldpeak": inputs.get("oldpeak"),
                    "slope": inputs.get("slope"),
                    "ca": inputs.get("ca"),
                    "thal": inputs.get("thal"),
                    "created_at": timestamp
                })
                patient_input_id = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            else:
                # PostgreSQL: use RETURNING clause
                insert_patient = text("""
                INSERT INTO patient_inputs 
                (age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, created_at)
                VALUES (:age, :sex, :cp, :trestbps, :chol, :fbs, :restecg, :thalach, :exang, :oldpeak, :slope, :ca, :thal, :created_at)
                RETURNING id
                """)
                result = conn.execute(insert_patient, {
                    "age": inputs.get("age"),
                    "sex": inputs.get("sex"),
                    "cp": inputs.get("cp"),
                    "trestbps": inputs.get("trestbps"),
                    "chol": inputs.get("chol"),
                    "fbs": inputs.get("fbs"),
                    "restecg": inputs.get("restecg"),
                    "thalach": inputs.get("thalach"),
                    "exang": inputs.get("exang"),
                    "oldpeak": inputs.get("oldpeak"),
                    "slope": inputs.get("slope"),
                    "ca": inputs.get("ca"),
                    "thal": inputs.get("thal"),
                    "created_at": timestamp
                })
                patient_input_id = result.scalar()
            
            # 2. Get model_version from model_artifacts based on model name
            get_version = text("""
            SELECT version FROM model_artifacts 
            WHERE model_type = :model_type 
            ORDER BY version DESC LIMIT 1
            """)
            
            version_result = conn.execute(get_version, {"model_type": model}).scalar()
            model_version = version_result or 1  # Default to version 1 if not found
            
            # 3. Insert into predictions table
            insert_pred = text("""
            INSERT INTO predictions (patient_input_id, model_version, probability, risk_band, created_at)
            VALUES (:patient_id, :model_version, :prob, :risk, :created_at)
            """)
            
            conn.execute(insert_pred, {
                "patient_id": patient_input_id,
                "model_version": model_version,
                "prob": probability,
                "risk": risk,
                "created_at": timestamp
            })
        
        logger.info(f"[SUCCESS] Prediction saved: {model} -> {risk} (patient_id: {patient_input_id})")
        return True
    except Exception as e:
        logger.error(f"[ERROR] Failed to save prediction: {e}")
        return False


def save_model_artifacts(
    model_type: str,
    preprocessor_path: str,
    model_path: str,
    metrics: Dict[str, float],
    test_metrics: Optional[Dict[str, float]] = None,
    description: str = ""
) -> int:
    """
    Save model artifacts and metrics to database.
    
    Args:
        model_type: Type of model (logreg, random_forest, ann)
        preprocessor_path: Path to preprocessor.joblib
        model_path: Path to model file
        metrics: Training metrics (auc, accuracy, f1_score, dataset_size)
        test_metrics: Test metrics (test_auc, test_accuracy, test_f1)
        description: Optional description
        
    Returns:
        int: version ID of inserted model_artifacts
    """
    engine = get_engine()
    
    try:
        with engine.begin() as conn:
            # Insert into model_artifacts
            if "sqlite" in DATABASE_URL:
                insert_artifacts = text("""
                INSERT INTO model_artifacts (preprocessor_path, model_path, model_type, description, trained_at)
                VALUES (:pre_path, :model_path, :model_type, :desc, :trained_at)
                """)
                conn.execute(insert_artifacts, {
                    "pre_path": preprocessor_path,
                    "model_path": model_path,
                    "model_type": model_type,
                    "desc": description,
                    "trained_at": datetime.now()
                })
                version = conn.execute(text("SELECT last_insert_rowid()")).scalar()
            else:
                # PostgreSQL: use RETURNING clause
                insert_artifacts = text("""
                INSERT INTO model_artifacts (preprocessor_path, model_path, model_type, description, trained_at)
                VALUES (:pre_path, :model_path, :model_type, :desc, :trained_at)
                RETURNING version
                """)
                result = conn.execute(insert_artifacts, {
                    "pre_path": preprocessor_path,
                    "model_path": model_path,
                    "model_type": model_type,
                    "desc": description,
                    "trained_at": datetime.now()
                })
                version = result.scalar()
            
            # Insert into model_metrics
            insert_metrics = text("""
            INSERT INTO model_metrics 
            (version, model_name, auc, accuracy, f1_score, dataset_size, test_auc, test_accuracy, test_f1, trained_at)
            VALUES (:version, :name, :auc, :acc, :f1, :size, :test_auc, :test_acc, :test_f1, :trained_at)
            """)
            
            conn.execute(insert_metrics, {
                "version": version,
                "name": model_type,
                "auc": metrics.get("auc", 0),
                "acc": metrics.get("acc", 0),
                "f1": metrics.get("f1", 0),
                "size": metrics.get("dataset_size", 0),
                "test_auc": test_metrics.get("auc") if test_metrics else None,
                "test_acc": test_metrics.get("acc") if test_metrics else None,
                "test_f1": test_metrics.get("f1") if test_metrics else None,
                "trained_at": datetime.now()
            })
        
        logger.info(f"[SUCCESS] Model artifacts saved: {model_type} (version: {version})")
        return version
    except Exception as e:
        logger.error(f"[ERROR] Failed to save model artifacts: {e}")
        raise


def get_predictions_df(limit: int = 100, include_inputs: bool = False) -> Optional[pd.DataFrame]:
    """Fetch recent predictions, optionally including patient inputs.

    Returns DataFrame columns:
    - id
    - timestamp (from created_at)
    - probability
    - risk (from risk_band)
    - model (from model_artifacts.model_type)
    - patient_input_id
    - optional patient input features when include_inputs=True
    """
    engine = get_engine()

    try:
        base_select = """
            p.id,
            p.created_at AS timestamp,
            p.probability,
            p.risk_band AS risk,
            ma.model_type AS model,
            p.patient_input_id
        """

        inputs_select = """
            , pi.age, pi.sex, pi.cp, pi.trestbps, pi.chol, pi.fbs, pi.restecg,
              pi.thalach, pi.exang, pi.oldpeak, pi.slope, pi.ca, pi.thal
        """ if include_inputs else ""

        query = text(f"""
        SELECT {base_select}{inputs_select}
        FROM predictions p
        JOIN model_artifacts ma ON p.model_version = ma.version
        LEFT JOIN patient_inputs pi ON p.patient_input_id = pi.id
        ORDER BY p.created_at DESC
        LIMIT :lim
        """)

        with engine.connect() as conn:
            df = pd.read_sql_query(query, conn, params={"lim": limit})

        if df.empty:
            logger.info("No predictions found in database")
            return pd.DataFrame()

        logger.info(f"[SUCCESS] Fetched {len(df)} predictions")
        return df
    except Exception as e:
        logger.error(f"[ERROR] Failed to fetch predictions: {e}")
        return None


def get_model_metrics(model_type: str) -> Optional[Dict[str, Any]]:
    """
    Get the latest metrics for a specific model type.
    
    Args:
        model_type: Type of model (logreg, random_forest, ann)
        
    Returns:
        dict: Model metrics or None if not found
    """
    engine = get_engine()
    
    try:
        query = text("""
        SELECT * FROM model_metrics 
        WHERE model_name = :model_type 
        ORDER BY version DESC LIMIT 1
        """)
        
        with engine.connect() as conn:
            result = conn.execute(query, {"model_type": model_type}).fetchone()
        
        if result:
            return dict(result._mapping)
        return None
    except Exception as e:
        logger.error(f"[ERROR] Failed to get model metrics: {e}")
        return None


def get_prediction_stats() -> Dict[str, Any]:
    """
    Get statistics about predictions.
    
    Returns:
        dict: Statistics including total count, by model, by risk level
    """
    engine = get_engine()
    
    try:
        query = text("""
        SELECT 
            COUNT(*) as total,
            COUNT(DISTINCT model) as models,
            COUNT(DISTINCT risk) as risk_levels
        FROM predictions
        """)
        
        with engine.connect() as conn:
            result = conn.execute(query)
            row = result.first()
            if row:
                stats = {
                    'total': row[0],
                    'models': row[1],
                    'risk_levels': row[2]
                }
            else:
                stats = {'total': 0, 'models': 0, 'risk_levels': 0}
        
        logger.info(f"[SUCCESS] Prediction stats: {stats['total']} total")
        return stats
    except Exception as e:
        logger.error(f"[ERROR] Failed to get stats: {e}")
        return {}


def get_db_info() -> Dict[str, Any]:
    """
    Get comprehensive database information.
    
    Returns:
        dict: Database type, connection status, table status, etc.
    """
    return {
        "type": get_db_type(),
        "url": DATABASE_URL.split("@")[0] + "@***" if "@" in DATABASE_URL else DATABASE_URL,
        "connected": test_connection(),
        "predictions_table_exists": table_exists("predictions"),
        "is_local": is_local_db(),
        "is_postgres": is_postgres_db(),
    }


def cleanup():
    """Cleanup resources - call on app shutdown."""
    logger.info("Cleaning up database resources...")
    # SQLAlchemy handles cleanup automatically
