# System Architecture

> **Overview**: How the Heart Disease Prediction System is designed and organized

---

##  High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACE                        │
│              (Streamlit Web Application)                │
│                 app/streamlit_app.py                    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────┐
│                  APPLICATION LAYER                       │
│            (Input Processing & Display Logic)           │
├─────────────────────────────────────────────────────────┤
│ • Form input validation                                 │
│ • Data preprocessing                                    │
│ • Risk visualization                                    │
│ • Prediction history display                            │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────┐
│                   ML/AI LAYER                            │
│              (src/hdp/ Package)                         │
├─────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────┐    │
│ │ inference.py - Model Loading & Inference       │    │
│ │ • Load trained models (.keras, .joblib)        │    │
│ │ • Run predictions                              │    │
│ │ • Return probabilities & risk bands            │    │
│ └─────────────────────────────────────────────────┘    │
│ ┌─────────────────────────────────────────────────┐    │
│ │ preprocess.py - Data Preprocessing             │    │
│ │ • Feature scaling/normalization                │    │
│ │ • Categorical encoding                         │    │
│ │ • Handle missing values                        │    │
│ └─────────────────────────────────────────────────┘    │
│ ┌─────────────────────────────────────────────────┐    │
│ │ models/ - Model Implementations                │    │
│ │ • ann.py - Neural Network (TensorFlow)         │    │
│ │ • logreg.py - Logistic Regression              │    │
│ │ • random_forest.py - Random Forest             │    │
│ │ • base.py - Base model class                   │    │
│ └─────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────┐
│                 PERSISTENCE LAYER                        │
│           (database.py & Database Driver)              │
├─────────────────────────────────────────────────────────┤
│ • Connection pooling                                    │
│ • CRUD operations                                       │
│ • Query execution                                       │
│ • Transaction management                               │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ↓
┌─────────────────────────────────────────────────────────┐
│                    DATABASE LAYER                        │
│    (SQLite / PostgreSQL / Supabase Cloud)              │
├─────────────────────────────────────────────────────────┤
│ • 4 normalized tables                                   │
│ • Indexes on key columns                               │
│ • Foreign key constraints                              │
│ • 920 patient records (training data)                  │
└─────────────────────────────────────────────────────────┘
```

---

##  Data Flow Diagram

```
User Input
    ↓
[Streamlit Form] (13 clinical parameters)
    ↓
[Validation] (range checks, type validation)
    ↓
[Preprocessing] (scale, normalize, encode)
    ↓
[Model Selection] (Choose best performing model)
    ↓
[Inference] (Neural Network / RF / LogReg)
    ↓
[Risk Calculation]
    ├─→ Probability (0-1)
    ├─→ Risk Band (Low/Medium/High)
    └─→ Confidence score
    ↓
[Database Storage] (Save prediction + patient data)
    ↓
[Visualization] (Display results, history chart)
    ↓
[User Output] (Web browser display)
```

---

##  Component Breakdown

### 1. Frontend Layer (`app/streamlit_app.py`)
**Responsibility**: User interface and interaction  
**Lines**: ~743  
**Key Responsibilities**:
- Accept 13-parameter patient input
- Validate input ranges
- Display forms and visualizations
- Show prediction results
- Display prediction history
- Manage session state

**Dependencies**:
- Streamlit (UI framework)
- Plotly (visualization)
- SQLAlchemy (DB access)
- inference.py (model prediction)

---

### 2. ML/Inference Layer (`src/hdp/inference.py`)
**Responsibility**: Load models and generate predictions  
**Functions**:
- `load_artifacts()` - Load trained models and preprocessor
- `predict_one()` - Single prediction with all 3 models
- `calculate_risk()` - Map probability to risk band

**Inputs**: 13 clinical parameters (normalized)  
**Outputs**: 
- Probability (0-1)
- Risk band (Low/Medium/High)
- Confidence score

---

### 3. Preprocessing Layer (`src/hdp/preprocess.py`)
**Responsibility**: Data transformation  
**Functions**:
- Feature scaling (StandardScaler)
- Categorical encoding (LabelEncoder)
- Missing value imputation
- Feature normalization

**Inputs**: Raw clinical values  
**Outputs**: Normalized numpy arrays

---

### 4. Model Layer (`src/hdp/models/`)
**Responsibility**: ML model implementations  

**Models**:
1. **ANN (Artificial Neural Network)**
   - Framework: TensorFlow 2.16

, Keras
   - Layers: Input → Dense(64) → Dense(32) → Dense(3)
   - Activation: ReLU → Softmax
   - Performance: 84.6% AUC
   - File: `models/ann.keras`

2. **Logistic Regression**
   - Framework: scikit-learn 1.4.2
   - Features: 13 input features
   - Performance: 82.1% AUC
   - File: `models/logreg.joblib`

3. **Random Forest**
   - Framework: scikit-learn 1.4.2
   - Trees: 100 decision trees
   - Performance: 80.5% AUC
   - File: `models/random_forest.joblib`

---

### 5. Database Layer (`src/hdp/database.py`)
**Responsibility**: Data persistence and retrieval  
**Size**: 616 lines  

**Key Functions**:
- `get_engine()` - Create/configure SQLAlchemy engine
- `test_connection()` - Verify DB connectivity
- `create_normalized_tables()` - Initialize schema
- `save_prediction()` - Insert prediction + patient data
- `fetch_recent_predictions()` - Get prediction history
- `save_model_artifacts()` - Store trained models
- `get_model_metrics()` - Retrieve model performance

**Supports**: SQLite, PostgreSQL, Supabase (any PostgreSQL-compatible DB)

---

### 6. Configuration Layer (`src/hdp/config.py`)
**Responsibility**: Environment-based configuration  

**Manages**:
- Database URL (from `.env`)
- Connection pool settings
- File paths (DATA_RAW, MODELS_DIR, etc.)
- Logging configuration
- Environment detection (dev/prod)

**Key Variables**:
```python
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./predictions.db")
DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "5"))
DATA_RAW = ROOT / "data" / "raw"
MODELS_DIR = ROOT / "models"
```

---

##  Training Pipeline

```
Raw UCI Dataset (heart.csv)
    ↓
[Exploratory Data Analysis]
├─→ Missing value analysis
├─→ Feature distribution
└─→ Target class balance
    ↓
[Data Preparation]
├─→ Handle missing values (median/mode)
├─→ Split train/test (80/20)
├─→ Stratified sampling
└─→ Feature scaling (StandardScaler)
    ↓
[Model Training]
├─→ Train Neural Network (TensorFlow)
│   └─→ Hyperparameter tuning
├─→ Train Logistic Regression
│   └─→ Feature selection
└─→ Train Random Forest
    └─→ Ensemble optimization
    ↓
[Model Evaluation]
├─→ Calculate metrics (AUC, Accuracy, F1)
├─→ Cross-validation (5-fold)
└─→ Performance comparison
    ↓
[Model Save]
├─→ ANN → ann.keras
├─→ LogReg → logreg.joblib
├─→ RF → random_forest.joblib
├─→ Preprocessor → preprocessor.joblib
└─→ Metrics → training_report.json
    ↓
[Ready for Deployment]
```

**Training Script**: `scripts/training/train_models.py`  
**Training Data**: `data/raw/heart.csv` (920 samples, 13 features)

---

##  External Dependencies

### Core ML/Data Libraries
```
numpy 1.26.4         - Numerical computing
pandas 2.2.2         - Data manipulation
scikit-learn 1.4.2   - Machine learning
scipy 1.12.0         - Scientific computing
tensorflow 2.16.1    - Deep learning
joblib 1.4.2         - Model serialization
```

### Application Framework
```
streamlit 1.35.0     - Web UI framework
sqlalchemy 2.0.30    - ORM & database abstraction
psycopg2 2.9.9       - PostgreSQL driver
```

### Visualization
```
plotly 5.21.0        - Interactive charts
```

---

## Database Schema

### Table: model_artifacts
```
Stores trained model metadata
├─ version (PK)           BIGSERIAL
├─ preprocessor_path      TEXT
├─ model_path             TEXT
├─ model_type             VARCHAR(50)
└─ trained_at             TIMESTAMP
```

### Table: model_metrics
```
Stores model performance metrics
├─ id (PK)               BIGSERIAL
├─ version (FK)          References model_artifacts
├─ auc                   DOUBLE PRECISION
├─ accuracy              DOUBLE PRECISION
├─ f1_score              DOUBLE PRECISION
├─ test_auc              DOUBLE PRECISION
└─ created_at            TIMESTAMP
```

### Table: patient_inputs
```
Stores patient clinical data (13 features)
├─ id (PK)               BIGSERIAL
├─ age                   INTEGER
├─ sex                   INTEGER (0=F, 1=M)
├─ cp                    INTEGER (chest pain type)
├─ trestbps              INTEGER (resting BP)
├─ chol                  INTEGER (cholesterol)
├─ fbs                   INTEGER (fasting BS)
├─ restecg               INTEGER (resting ECG)
├─ thalach               INTEGER (max heart rate)
├─ exang                 INTEGER (exercise angina)
├─ oldpeak               DOUBLE PRECISION (ST depression)
├─ slope                 INTEGER (ST slope)
├─ ca                    INTEGER (coronary vessels)
├─ thal                  INTEGER (thalassemia)
└─ created_at            TIMESTAMP
```

### Table: predictions
```
Stores prediction results
├─ id (PK)                   BIGSERIAL
├─ patient_input_id (FK)     References patient_inputs
├─ model_version (FK)        References model_artifacts
├─ probability               DOUBLE PRECISION (0-1)
├─ risk_band                 VARCHAR(20) (Low/Medium/High)
├─ created_at                TIMESTAMP
└─ Index on (created_at DESC) for fast history queries
```

---

##  Security Architecture

### Credential Management
```
.env (Git Ignored)
  ↓
os.getenv() in config.py
  ↓
SQLAlchemy Engine (Connection Pool)
  ↓
Database Driver (psycopg2 for PostgreSQL)
```

### Best Practices Applied
 Environment variables for secrets  
 Connection pooling (prevents connection exhaustion)  
 Prepared statements (prevents SQL injection)  
 Input validation (range checks, type validation)  
 No hardcoded credentials  

---

##  Deployment Architecture

### Development
```
Local Machine
├─ .venv/ (Virtual environment)
├─ SQLite database (local file)
└─ Streamlit dev server
```

### Staging
```
Server
├─ Python environment
├─ PostgreSQL database (local)
└─ Streamlit running with gunicorn
```

### Production
```
Cloud (AWS/Azure/GCP)
├─ Python container (Docker)
├─ PostgreSQL RDS or Supabase
├─ Streamlit Cloud or Heroku
└─ Environment variables from secrets manager
```

---

##  Scalability Considerations

### Current Limitations
- Single deployment node
- No load balancing
- Sequential prediction processing

### Scaling Strategy (Future)
1. **Database**: Use PostgreSQL via Supabase (cloud-managed)
2. **Web Server**: Deploy with Gunicorn + Nginx
3. **Load Balancing**: Use reverse proxy (Nginx/HAProxy)
4. **Caching**: Add Redis for session state
5. **API**: Create REST API for predictions (vs Streamlit only)
6. **Async Processing**: Use Celery for batch predictions

---

##  Performance Characteristics

### Prediction Speed
```
Preprocessing:     ~10ms
Model Inference:   ~50-100ms (depending on model)
Database Insert:   ~20-50ms
Total RT:          <200ms (sub-200ms is excellent)
```

### Database Performance
```
Model: 1000 concurrent users
├─ Read (history): ~50ms
├─ Write (prediction): ~100ms
└─ Connection pool: 5-20 connections (configurable)
```

### Memory Usage
```
App Startup:       ~200MB
Model Loading:     ~150MB (all 3 models in memory)
Per Prediction:    ~10MB
```

---

##  Development Workflow

```
1. Feature Branch
   └─→ git checkout -b feature/xyz

2. Make Changes
   ├─→ Edit code in src/hdp/
   ├─→ Write tests in tests/
   └─→ Update documentation

3. Testing
   ├─→ pytest tests/ -v
   ├─→ Test locally with Streamlit
   └─→ Test with different databases

4. Commit
   └─→ git commit -m "Add feature: xyz"

5. Push & PR
   ├─→ git push origin feature/xyz
   └─→ Create pull request on GitHub

6. Review & Merge
   ├─→ Code review
   └─→ git merge to main

7. Deploy
   └─→ Automated via GitHub Actions (if configured)
```

---

##  Related Documentation

- **[DATABASE_SETUP.md](DATABASE_SETUP.md)** - Database configuration
- **[README.md](../README.md)** - Project overview
- **[REPOSITORY_STRUCTURE.md](../REPOSITORY_STRUCTURE.md)** - File organization

---

##  Key Design Principles

 **Modularity** - Each component has single responsibility  
 **Reusability** - Core ML classes used by both CLI and web interface  
 **Scalability** - Database abstraction supports multiple backends  
 **Maintainability** - Clear separation, good documentation  
 **Security** - Environment-based config, no hardcoded secrets  
 **Flexibility** - Easy to swap models or add new ones  

---

**Last Updated**: March 2, 2026  
**Status**: Production-ready  
**Maintainers**: Project Team
