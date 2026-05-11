# Heart Disease Prediction using Deep Learning with Multi-Class Classification

> AI-powered heart disease risk prediction system with 3-class classification (Low/Medium/High)

A clinical decision support system using ensemble ML and deep neural networks on 920 patients from 4 medical centers.

**Virtual University of Pakistan - Final Year Project**  
**Student:** Shakeel Ahmed (BC240221355) | **Supervisor:** Laraib Sana

---

## Quick Start

### Option 1: Interactive Launcher (Recommended)

```bash
git clone https://github.com/shakeelqureshiajk/heart-disease-dl-multiclass.git
cd heart-disease-dl-multiclass
py -3.11 setup.py  # Windows: use Python 3.11 explicitly
# python3.11 setup.py  # Linux/Mac equivalent
```

**2. Run:**
```bash
.venv\Scripts\Activate.ps1      # Windows PowerShell
python run.py                    # Launch interactive menu
# Select option 2: Run Streamlit app
```

Open http://localhost:8501 in browser.

---

## Features

**Clinical:**
- Analyzes 13 clinical parameters instantly
- 3-class risk stratification (Low/Medium/High)  
- Real-time predictions (<100ms)
- Confidence scores for each class

**Models:**
- Random Forest (AUC: 0.846) - Recommended
- Logistic Regression (AUC: 0.823)
- Neural Network (AUC: 0.825)

**Application:**
- Interactive Streamlit web interface
- Prediction history with database
- CSV export functionality
- Clinical insights & visualizations

---

## Installation

**Requirements:** Python 3.11+, 4GB RAM

```bash
# Automatic setup
py -3.11 setup.py  # Windows
python3.11 setup.py  # Linux/Mac

# Manual setup
py -3.11 -m venv .venv  # Windows
.venv\Scripts\Activate.ps1  # Windows PowerShell
source .venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```

---

## Dataset

**UCI Heart Disease (920 patients, 4 medical centers)**

| Center | Location | Count |
|--------|----------|-------|
| Cleveland Clinic | USA | 303 |
| Hungarian Institute | Hungary | 294 |
| Switzerland Hospital | Switzerland | 123 |
| VA Medical Center | USA | 200 |

**Risk Distribution:** Low 44.7%, Medium 28.8%, High 26.5%

---

## Training Models

```bash
# Train all models
python scripts/training/train_models.py

# OR via launcher
python run.py  # Select option 1
```

Generates: `models/logreg.joblib`, `models/random_forest.joblib`, `models/ann.keras`

---

## Testing

```bash
# Test predictions
python tests/test_predictions.py

# Test risk classification
python tests/test_risk_banding.py

# Test database
python scripts/database_tests/test_database_module.py

python scripts/database_tests/test_database_predictions.py
```

---

## Database

**Default:** SQLite (zero configuration)  
**Production:** PostgreSQL or Supabase

Setup:
```bash
python scripts/setup_database.py
```

See [docs/DATABASE_SETUP.md](docs/DATABASE_SETUP.md) for complete guide.

---

## Project Structure

```
heart-disease-dl-multiclass/
├── run.py                    # Interactive launcher
├── setup.py                  # Automated setup script
├── requirements.txt          # Dependencies
├── app/streamlit_app.py      # Web interface
├── src/hdp/                  # Core ML code
│   ├── config.py            # Configuration
│   ├── inference.py         # Predictions
│   ├── preprocess.py        # Data pipeline
│   └── models/              # Model implementations
├── scripts/
│   ├── training/train_models.py
│   └── database_tests/
├── tests/                    # Unit tests
├── data/raw/                 # Datasets
├── models/                   # Pre-trained models
├── docs/                     # Documentation
└── sql/init_db.sql          # Database schema
```

---

## Technical Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit 1.35 |
| ML | scikit-learn 1.4.2 |
| DL | TensorFlow 2.20 |
| Data | pandas 2.2.2, numpy 1.26.4 |
| Database | SQLite / PostgreSQL |
| Language | Python 3.11 |

---

## Model Performance

| Model | AUC | Accuracy | Speed |
|-------|-----|----------|-------|
| **Random Forest** | **0.846** | 68.5% | 50ms |
| Logistic Regression | 0.823 | 62.5% | 20ms |
| Neural Network | 0.825 | 65.8% | 80ms |

---


## Troubleshooting

**Models not found?**
```bash
python scripts/training/train_models.py
```

**Database connection failed?**
```bash
python scripts/setup_database.py  # Reconfigure
```

**Port in use?**
```bash
streamlit run app/streamlit_app.py --server.port 8502
```

---

## Dataset Attribution

**UCI Machine Learning Repository**  
Detrano, R., et al. (1989). International application of a new probability algorithm for the diagnosis of coronary artery disease. American Journal of Cardiology, 64, 304-310.

---

## Contact

**Shakeel Ahmed**  
Student ID: BC240221355  
Virtual University of Pakistan

**Email:**
- Academic: bc240221355sah@vu.edu.pk
- Personal: shakeelqureshiajk@gmail.com

**GitHub:** [shakeelqureshiajk/heart-disease-dl-multiclass](https://github.com/shakeelqureshiajk/heart-disease-dl-multiclass)  
*Repository is private. Please contact for access.*



**Last Updated:** March, 2026  
