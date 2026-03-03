-- Heart Disease Prediction using Deep Learning with Multi-Class Classification
-- Complete PostgreSQL schema used by the project
-- Source of truth: src/hdp/database.py (create_normalized_tables)
-- Usage:
--   psql -U hdp_user -h localhost -d hdp -f sql/init_db.sql

BEGIN;

-- Optional: if an old/legacy predictions table exists (timestamp/model/risk/inputs_json),
-- rename it so the normalized schema can be created safely.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'predictions'
    )
    AND EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'predictions' AND column_name = 'timestamp'
    )
    AND NOT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'predictions' AND column_name = 'model_version'
    )
    AND NOT EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'predictions_legacy'
    )
    THEN
        ALTER TABLE public.predictions RENAME TO predictions_legacy;
    END IF;
END
$$;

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
    CONSTRAINT fk_model_metrics_version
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
    CONSTRAINT fk_predictions_patient
        FOREIGN KEY (patient_input_id) REFERENCES patient_inputs(id) ON DELETE CASCADE,
    CONSTRAINT fk_predictions_model
        FOREIGN KEY (model_version) REFERENCES model_artifacts(version) ON DELETE RESTRICT
);

-- Indexes aligned with project queries
CREATE INDEX IF NOT EXISTS idx_predictions_created
    ON predictions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_model_version
    ON predictions(model_version);
CREATE INDEX IF NOT EXISTS idx_predictions_risk_band
    ON predictions(risk_band);
CREATE INDEX IF NOT EXISTS idx_patient_created
    ON patient_inputs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_model_artifacts_type
    ON model_artifacts(model_type);
CREATE INDEX IF NOT EXISTS idx_model_metrics_name
    ON model_metrics(model_name);

-- Convenience view for reporting / quick manual queries
CREATE OR REPLACE VIEW v_prediction_history AS
SELECT
    p.id,
    p.created_at AS timestamp,
    ma.model_type AS model,
    p.risk_band AS risk,
    p.probability,
    p.patient_input_id,
    pi.age,
    pi.sex,
    pi.cp,
    pi.trestbps,
    pi.chol,
    pi.fbs,
    pi.restecg,
    pi.thalach,
    pi.exang,
    pi.oldpeak,
    pi.slope,
    pi.ca,
    pi.thal
FROM predictions p
JOIN model_artifacts ma ON p.model_version = ma.version
LEFT JOIN patient_inputs pi ON p.patient_input_id = pi.id;

-- Grants (expects role hdp_user to exist)
GRANT USAGE ON SCHEMA public TO hdp_user;
GRANT CREATE ON SCHEMA public TO hdp_user;

GRANT SELECT, INSERT, UPDATE, DELETE
    ON TABLE model_artifacts, model_metrics, patient_inputs, predictions
    TO hdp_user;

GRANT SELECT ON TABLE v_prediction_history TO hdp_user;

GRANT USAGE, SELECT
    ON SEQUENCE model_artifacts_version_seq,
               model_metrics_id_seq,
               patient_inputs_id_seq,
               predictions_id_seq
    TO hdp_user;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO hdp_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO hdp_user;

COMMIT;
