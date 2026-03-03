# Heart Disease Prediction using Deep Learning with Multi-Class Classification

> **AI-Powered Multi-Class Cardiac Risk Assessment**

A comprehensive clinical decision support system that predicts heart disease risk (Low, Medium, High) using ensemble machine learning and deep neural networks.

**Virtual University of Pakistan - Final Year Project**  
**Student:** Shakeel Ahmed (BC240221355) | **Supervisor:** Laraib Sana | **Status:** [PRODUCTION READY]

---

## Quick Navigation

| Section | Description |
|---------|-------------|
| [Overview](#overview) | Project introduction and problem statement |
| [Quick Start](#quick-start) | Get running in 5 minutes |
| [Installation](#installation) | Detailed setup instructions |
| **[GitHub Setup →](GITHUB_SETUP.md)** | **Complete guide for cloning from GitHub** |
| [Dataset](#dataset) | Data information (920 patients, 4 hospitals) |
| [Training](#training-models) | How to train the 3 models |
| [Web App](#running-the-application) | Launch the Streamlit interface |
| [Testing](#testing) | Verify everything works |
| **[Testing Guide →](TESTING_GUIDE.md)** | **How to run test files** |
| [Structure](#project-structure) | Project organization |
| [Architecture](#technical-architecture) | System design and flow |
| [Performance](#model-performance) | Model metrics and comparison |
| [Database](#database-setup) | PostgreSQL configuration |
| **[Path Framework →](docs/PATH_AND_PORTABILITY.md)** | **How paths work (for developers)** |
| [API](#api-usage) | Python API for developers |
| [Troubleshooting](#troubleshooting) | Common issues and solutions |

---

## Overview

### The Problem

Heart disease is the **#1 cause of death worldwide** (WHO, 2023). Traditional diagnosis relies on:
- Manual evaluation by physicians (time-consuming)
- Subjective interpretation (prone to human error)
- Limited availability of specialists

### Our Solution

An **AI-powered clinical decision support system** that:
- [OK] Analyzes 13 clinical parameters instantly
- [OK] Provides 3-class risk stratification (Low/Medium/High)
- [OK] Delivers predictions in <100ms
- [OK] Trained on 920 patients from 4 major medical centers
- [OK] Achieves 84.6% AUC (excellent diagnostic performance)

### Why This Project Matters

- **Early Detection**: Identifies high-risk patients before symptoms worsen
- **Data-Driven**: Eliminates subjectivity in initial assessment  
- **Scalable**: Can screen thousands of patients efficiently
- **Educational**: Demonstrates real-world ML/DL application

---

## Quick Start

### Option 1: Interactive Launcher (Recommended)

```bash
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1  # Windows PowerShell

# 2. Run the launcher
.\.venv\Scripts\python.exe run.py
```

The launcher provides a menu with all common tasks:
- Train models
- Run Streamlit app
- Setup database
- View documentation
- And more!

### Option 2: Manual Commands

```bash
# 1. Install dependencies
.\.venv\Scripts\pip.exe install -r requirements.txt

# 2. Train models
.\.venv\Scripts\python.exe scripts/training/train_models.py

# 3. Launch app
.\.venv\Scripts\streamlit.exe run app/streamlit_app.py
```

Open http://localhost:8501 in your browser!

---

## 🧭 Script Roles

Use these scripts as the official workflow for setup and operation:

- `run.py`  
  Main launcher for common project tasks (train, app, tests, setup).
- `setup_database.py`  
  Interactive `.env` configuration wizard for SQLite, PostgreSQL, or Supabase.
- `setup_postgresql.py`  
  PostgreSQL-specific initialization and schema verification (`model_artifacts`, `model_metrics`, `patient_inputs`, `predictions`).
- `reset_postgresql_db.py`  
  Admin recovery tool that drops and recreates `hdp` database, then re-grants privileges.

Notes:
- `reset_postgresql_db.py` is destructive and should only be used for recovery/reset workflows.
- Feature-inspection helper scripts are kept under `scripts/debug/` (not required for runtime).

---

## Features

### Clinical Capabilities
- **13 Health Parameters**: Age, sex, chest pain, BP, cholesterol, blood sugar, ECG, heart rate, exercise angina, ST depression, ST slope, vessels, thalassemia
- **3-Class Risk Assessment**: Low (0-33%), Medium (33-66%), High (66-100%)
- **Confidence Scores**: Percentage probability for each class
- **Clinical Insights**: Shows key risk factors

### Three ML/DL Models
1. **Random Forest** (Recommended) - Test AUC: 0.846, Fast, Robust
2. **Logistic Regression** (Baseline) - Test AUC: 0.823, Interpretable
3. **Neural Network** (Deep Learning) - Test AUC: 0.825, TensorFlow/Keras

### Web Application
- Interactive Streamlit interface
- Real-time predictions (<100ms)
- Sample patient data loader
- Prediction history with PostgreSQL
- CSV export functionality
- Interactive Plotly visualizations

---

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 12+ (optional, for history)
- 4GB RAM minimum

### Step-by-Step Setup

```bash
# 1. Navigate to project (after cloning from GitHub)
cd Heart-Disease-Prediction  # or your project directory name

# 2. Create virtual environment
python -m venv .venv

# 3. Activate environment
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
# OR
.venv\Scripts\activate.bat    # Windows CMD
# OR
source .venv/bin/activate       # Linux/Mac

# 4. Install dependencies
.\.venv\Scripts\pip.exe install -r requirements.txt  # Windows
# OR
pip install -r requirements.txt  # If venv activated (Linux/Mac)
```

### Core Dependencies
- numpy 1.26.4, pandas 2.2.2
- scikit-learn 1.4.2, tensorflow 2.20.0  
- streamlit 1.35.0, plotly 5.21.0
- sqlalchemy 2.0.30, psycopg2 2.9.9

---

## [DATA] Dataset

### UCI Heart Disease Dataset (Multi-Institutional)

**Sources:** 4 major medical centers  
**Total Patients:** 920 (after merging)  
**Features:** 13 clinical parameters  
**Target:** 3-class risk (Low/Medium/High)

| Institution | Location | Patients |
|-------------|----------|----------|
| Cleveland Clinic | USA | 303 |
| Hungarian Institute | Hungary | 294 |
| Switzerland Hospital | Switzerland | 123 |
| VA Medical Center | USA | 200 |

### Features Explained

| Feature | Description | Range |
|---------|-------------|-------|
| age | Age in years | 29-77 |
| sex | Gender | 0=Female, 1=Male |
| cp | Chest pain type | 0-3 |
| trestbps | Resting blood pressure (mm Hg) | 94-200 |
| chol | Cholesterol (mg/dl) | 126-564 |
| fbs | Fasting blood sugar >120 | 0=No, 1=Yes |
| restecg | ECG results | 0-2 |
| thalach | Max heart rate | 71-202 |
| exang | Exercise angina | 0=No, 1=Yes |
| oldpeak | ST depression | 0-6.2 |
| slope | ST slope | 1-3 |
| ca | Coronary vessels | 0-3 |
| thal | Thalassemia | 3/6/7 |

### Class Distribution
- **Low Risk:** 412 patients (44.7%)
- **Medium Risk:** 266 patients (28.8%)
- **High Risk:** 242 patients (26.5%)

**File:** `data/raw/heart.csv` (920 rows × 14 columns)

---

## Training Models

### Train All Models (Recommended)

```bash
# Windows (using venv directly)
.\.venv\Scripts\python.exe scripts/training/train_models.py

# OR if venv is activated
python scripts/training/train_models.py

# OR use the interactive launcher
python run.py  # Then select option 1
```

**Output:**
```
Training Logistic Regression...
  Test AUC: 0.8230 | Accuracy: 62.5%
  Model saved: models/logreg.joblib

Training Random Forest...
  Test AUC: 0.8460 | Accuracy: 68.5%
  Model saved: models/random_forest.joblib

Training Neural Network...
  Test AUC: 0.8253 | Accuracy: 65.8%
  Model saved: models/ann.keras

[OK] ALL MODELS TRAINED SUCCESSFULLY!
```

### Train Individual Models

```bash
# Logistic Regression (~5 sec)
.\.venv\Scripts\python.exe -m src.hdp.models.logreg

# Random Forest (~30 sec)
.\.venv\Scripts\python.exe -m src.hdp.models.random_forest

# Neural Network (~60 sec)
.\.venv\Scripts\python.exe -m src.hdp.models.ann
```

### Training Details

**Data Split:** 80% training (736), 20% test (184), stratified  
**Preprocessing:** Median imputation, standard scaling, one-hot encoding  
**Validation:** 80/20 stratified split

**Models Generated:**
```
models/
├── preprocessor.joblib      # Data pipeline
├── logreg.joblib           # Logistic Regression
├── random_forest.joblib    # Random Forest
├── ann.keras               # Neural Network
└── training_report.json    # Metrics
```

---

## Running the Application

### Launch Web Interface

```bash
# Windows (using venv directly)
.\.venv\Scripts\streamlit.exe run app/streamlit_app.py

# OR if venv is activated
streamlit run app/streamlit_app.py
```

**Access:** http://localhost:8501

### Interface Sections

1. **Patient Data Input**
   - Vital Signs (age, sex, BP, heart rate)
   - Lab Results (cholesterol, blood sugar, vessels)
   - ECG & Exercise (ECG, angina, ST data, thalassemia)

2. **Model Selection** (Sidebar)
   - Random Forest (recommended)
   - Logistic Regression
   - Neural Network

3. **Prediction Results**
   - Risk badge (color-coded)
   - Confidence percentage
   - Class probability chart
   - Key risk factors
   - Clinical recommendation

4. **Prediction History**
   - Table of past predictions
   - CSV download
   - Automatic saving to PostgreSQL

5. **Dataset Insights**
   - Risk distribution charts
   - Interactive visualizations

### Quick Demo

Click **"Load Sample Patient"** button to test with pre-filled data.

---

## Testing

### Quick Test (All Tests)

```bash
# Use the interactive launcher
python run.py  # Then select option 5

# OR run manually
python scripts/database_tests/test_database_module.py
python scripts/database_tests/test_database_predictions.py
python tests/test_predictions.py
```

### Test Model Predictions

```bash
# Windows (using venv directly)
.\.venv\Scripts\python.exe tests/test_predictions.py

# OR if venv is activated
python tests/test_predictions.py
```

**Expected Output:**
```
Testing all 3 models...

[RANDOM_FOREST]
  Risk Classification: Low
  Confidence: 85.2%
  Class Probabilities:
    Low   : 85.2%
    Medium: 12.3%
    High  :  2.5%

[OK] TESTING COMPLETE!
```

### Test Database Connection

```bash
# Windows (using venv directly)
.\.venv\Scripts\python.exe scripts/database_tests/test_database_module.py

# OR if venv is activated
python scripts/database_tests/test_database_module.py

# OR use the launcher
python run.py  # Then select option 5
```

**Expected Output:**
```
[OK] CONNECTION SUCCESSFUL!
Database Type: SQLite (Local)
[OK] Predictions table ready
[OK] DATABASE IS READY TO USE!
```

### Test Database Predictions

```bash
python scripts/database_tests/test_database_predictions.py

# OR use the launcher
python run.py  # Then select option 5
```

### Run Unit Tests

```bash
# Windows (using venv directly)
.\.venv\Scripts\python.exe -m pytest tests/

# OR if venv is activated
python -m pytest tests/
```

---

## [FOLDER] Project Structure

```
Heart-Disease-Prediction/
│
├── [FILE] Main Entry Points
│   ├── run.py                       # [NEW] Interactive launcher (recommended)
│   ├── setup_database.py            # Database setup wizard
│   └── requirements.txt             # Dependencies
│
├── [DOCS] Documentation
│   ├── README.md                    # This file (comprehensive guide)
│   ├── DATABASE_GUIDE.md            # [NEW] Complete database documentation
│   ├── SRS Document.md              # Requirements specification
│   └── Project Description.txt      # Project overview
│
├── [SCRIPTS] Scripts (Organized)
│   └── scripts/
│       ├── README.md                # [NEW] Scripts documentation
│       ├── training/
│       │   └── train_models.py      # Master training orchestrator
│       └── database_tests/
│           ├── test_database_module.py       # DB connection tests
│           ├── test_database_predictions.py  # DB operations tests
│           └── test_db_connection.py         # Legacy PostgreSQL test
│
├── [DATABASE] SQL
│   └── sql/
│       └── init_db.sql              # PostgreSQL schema + grants
│
├── [APPLICATION] Application
│   └── app/
│       └── streamlit_app.py         # Web interface (500+ lines)
│
├── [DATA] Data
│   └── data/raw/
│       ├── heart.csv                # Training dataset (920 rows)
│       └── heart_sample.csv         # Test sample
│
├── [MODELS] Models (Generated)
│   └── models/
│       ├── logreg.joblib
│       ├── random_forest.joblib
│       ├── ann.keras
│       ├── preprocessor.joblib
│       └── training_report.json
│
├── [CODE] Source Code
│   └── src/hdp/
│       ├── config.py                # Settings (DB, paths, env vars)
│       ├── database.py              # [NEW] Database operations module
│       ├── data_schema.py           # Feature definitions
│       ├── preprocess.py            # Data preprocessing pipeline
│       ├── inference.py             # Prediction engine
│       └── models/
│           ├── base.py              # Shared base classes
│           ├── logreg.py            # Logistic Regression + training
│           ├── random_forest.py     # Random Forest + training
│           └── ann.py               # Neural Network + training
│
├── [TESTS] Tests
│   └── tests/
│       ├── test_predictions.py      # Model prediction tests
│       └── test_risk_banding.py     # Risk classification tests
│
├── [NOTEBOOKS] Notebooks
│   └── notebooks/01_data_exploration.ipynb
│
├── [REPORTS] Reports (Generated)
│   └── reports/prediction_history.csv
│
├── [DATA_STORAGE] Database (Generated)
│   ├── .env                         # Database credentials (git-ignored)
│   ├── .env.example                 # Configuration template
│   └── predictions.db               # SQLite database (if using SQLite)
│
└── [ARCHIVE] Archive
    └── archive/                     # Legacy/backup files
    └── _OLD_DATABASE_DOCS/          # Previous database documentation
```

---

## 🏗 Technical Architecture

### System Flow

```
Patient Data → Validation → Preprocessing → Model Inference → Risk Classification → Database Storage → Visualization
```

### Detailed Pipeline

1. **Input:** Web form / Python API
2. **Validation:** Check data types, ranges
3. **Preprocessing:**
   - Missing value imputation (median/mode)
   - Feature scaling (StandardScaler)
   - Categorical encoding (OneHot)
4. **Inference:** 3 models process in parallel
5. **Classification:** Map probabilities to Low/Medium/High
6. **Storage:** Save to PostgreSQL (optional)
7. **Output:** Risk badge, confidence, charts

### Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Frontend | Streamlit | 1.35 |
| Visualization | Plotly | 5.21 |
| ML | scikit-learn | 1.4.2 |
| DL | TensorFlow/Keras | 2.20.0 |
| Data | pandas/numpy | 2.2.2 / 1.26.4 |
| Database | PostgreSQL | 18.1 |
| ORM | SQLAlchemy | 2.0.30 |
| Language | Python | 3.11 |

---

## [DATA] Model Performance

### Test Results (920-Patient Dataset)

| Model | Test AUC | Accuracy | F1-Score | Speed |
|-------|----------|----------|----------|-------|
| **Random Forest** | **0.846** | 68.5% | 0.682 | 50ms |
| Logistic Regression | 0.823 | 62.5% | 0.611 | 20ms |
| Neural Network | 0.825 | 65.8% | 0.654 | 80ms |

### Why Random Forest Wins
[OK] Highest AUC (0.846) - best discrimination  
[OK] Fast inference (50ms)  
[OK] Robust to missing values  
[OK] No overfitting  
[OK] Feature importance available

### Clinical Significance
- **High Sensitivity:** Catches 72% of high-risk cases
- **Multi-Center Validation:** Trained on 4 hospitals
- **Balanced:** Good performance across all 3 risk levels

---

## [DATABASE] Database Setup

### Quick Start (Zero Configuration)

**Default:** SQLite database (works immediately, no setup needed!)

```bash
# Just run the app - database auto-created
python -m streamlit run app/streamlit_app.py
```

Predictions are automatically saved to `predictions.db` file.

### Advanced Setup (PostgreSQL or Supabase)

**For production or team use:**

```bash
# Option 1: Interactive setup wizard (recommended)
python setup_database.py

# Option 2: Manual setup
# See DATABASE_GUIDE.md for complete instructions

# Option 3: Initialize schema directly from SQL file (PostgreSQL)
psql -U hdp_user -h localhost -d hdp -f sql/init_db.sql
```

**Supported databases:**
- **SQLite** - Zero setup (default, recommended for development)
- **PostgreSQL** - Local or remote (for teams)
- **Supabase** - Cloud PostgreSQL (recommended for production)

### Configuration

Create `.env` file:
```env
# SQLite (default - no setup needed)
DATABASE_URL=sqlite:///./predictions.db

# PostgreSQL (local)
DATABASE_URL=postgresql://hdp_user:hdp_pass@localhost:5432/hdp

# Supabase (cloud)
DATABASE_URL=postgresql://postgres.xxx:pass@db.xxx.supabase.co:5432/postgres
```

**Switch databases:** Just change `DATABASE_URL` in `.env` and restart - no code changes needed!

### Testing Database

```bash
# Test connection
python scripts/database_tests/test_database_module.py

# Test predictions save/retrieve
python scripts/database_tests/test_database_predictions.py

# OR use the launcher
python run.py  # Options 3 or 4
```

### Complete Database Documentation

See **[DATABASE_GUIDE.md](./DATABASE_GUIDE.md)** for:
- Detailed setup instructions for each database
- PostgreSQL local setup (Windows/Linux/Mac)
- Supabase cloud setup
- Complete API reference
- Troubleshooting
- Security best practices

Or set environment variable:
```bash
$env:DATABASE_URL = "postgresql://user:pass@host:port/dbname"
```

### Without Database

App works without PostgreSQL but won't save prediction history.

---

## [TOOLS] API Usage

### Python API (Programmatic Access)

```python
from src.hdp.inference import load_artifacts, predict_one

# Load model
artifacts = load_artifacts("random_forest")

# Patient data
patient = {
    "age": 55, "sex": 1, "cp": 1,
    "trestbps": 130, "chol": 245,
    "fbs": 0, "restecg": 1,
    "thalach": 120, "exang": 0,
    "oldpeak": 0.5, "slope": 2,
    "ca": 0, "thal": 3
}

# Predict
result = predict_one(patient, artifacts)

# Access results
print(f"Risk: {result['risk']}")          # Low/Medium/High
print(f"Confidence: {result['probability']:.1%}")  # 85.2%
print(f"Probabilities: {result['probas']}")        # All classes
```

### Batch Predictions

```python
import pandas as pd

df = pd.read_csv("patients.csv")
artifacts = load_artifacts("random_forest")

results = []
for idx, row in df.iterrows():
    prediction = predict_one(row.to_dict(), artifacts)
    results.append({
        'patient_id': idx,
        'risk': prediction['risk'],
        'confidence': prediction['probability']
    })

pd.DataFrame(results).to_csv("predictions.csv", index=False)
```

### Different Models

```python
# Logistic Regression
lr_result = predict_one(patient, load_artifacts("logreg"))

# Random Forest
rf_result = predict_one(patient, load_artifacts("random_forest"))

# Neural Network
nn_result = predict_one(patient, load_artifacts("ann"))
```

---

## [DEBUG] Troubleshooting

### Issue 1: Models Not Found

**Error:** `FileNotFoundError: models/random_forest.joblib`

**Solution:**
```bash
.\.venv\Scripts\python.exe train_models.py
```

### Issue 2: Database Connection Failed

**Error:** `OperationalError: connection refused`

**Solution:**
```bash
# Check PostgreSQL is running
Get-Service postgresql*  # Windows
sudo systemctl status postgresql  # Linux

# Start service
Start-Service postgresql-x64-18  # Windows
sudo systemctl start postgresql   # Linux
```

### Issue 3: Port Already in Use

**Error:** `OSError: Address already in use`

**Solution:**
```bash
.\.venv\Scripts\streamlit.exe run app/streamlit_app.py --server.port 8502
```

### Issue 4: TensorFlow Import Error

**Error:** `ImportError: DLL load failed`

**Solution:**
```bash
.\.venv\Scripts\pip.exe uninstall tensorflow
.\.venv\Scripts\pip.exe install tensorflow==2.20.0
```

### Issue 5: Import Errors

**Error:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```bash
.\.venv\Scripts\Activate.ps1  # Activate venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

### Getting Help

1. Check logs in terminal
2. Verify installation: `.\.venv\Scripts\python.exe --version`, `.\.venv\Scripts\pip.exe list`
3. Test components: `.\.venv\Scripts\python.exe test_db_connection.py`
4. Run tests: `.\.venv\Scripts\python.exe -m pytest tests/`

---

## [INFO] License & Attribution

### Dataset Source

**UCI Machine Learning Repository**  
**Citation:**  
Detrano, R., et al. (1989). International application of a new probability algorithm for the diagnosis of coronary artery disease. American Journal of Cardiology, 64, 304-310.

**Data Providers:**
- Cleveland Clinic Foundation (USA)
- Hungarian Institute of Cardiology
- University Hospital, Basel (Switzerland)
- V.A. Medical Center, Long Beach (USA)

### Project Information

**Institution:** Virtual University of Pakistan  
**Program:** Computer Science  
**Academic Year:** 2025-2026  
**Student:** Shakeel Ahmed (BC240221355)  
**Supervisor:** Laraib Sana

### [WARNING] Medical Disclaimer

This system is a **research prototype** for educational purposes only.  
**NOT approved for clinical diagnosis.**  
Always consult licensed healthcare professionals for medical decisions.

---

## [LEARN] Acknowledgments

- **scikit-learn, TensorFlow, Streamlit Teams** - Open-source frameworks
- **UCI ML Repository** - Dataset provision
- **Virtual University of Pakistan** - Academic support
- **4 Medical Centers** - Data collection

---

## [CONTACT] Contact

**Shakeel Ahmed**  
Student ID: BC240221355  
Virtual University of Pakistan

**For Issues:** Check [Troubleshooting](#-troubleshooting)  
**Documentation:** This README + QUICKSTART.md + SRS Document.md

---

## [STATS] Project Stats

**Timeline:** 4 months (Sep 2025 - Jan 2026)  
**Code:** ~2,500 lines across 16 Python files  
**Dataset:** 920 patients, 13 features, 3 classes  
**Models:** 3 algorithms (LR, RF, NN)  
**Best AUC:** 0.846 (Random Forest)  
**Inference:** <100ms per prediction

---

**Last Updated:** January 20, 2026  
**Version:** 2.0  
**Status:** [OK] Production Ready

**Made with dedication for improving heart disease detection through AI**
