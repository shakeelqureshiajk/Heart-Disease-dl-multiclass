````markdown
# Project File Structure & Repository Management Guide

> **Status**: Complete analysis of current structure with recommendations for optimization

---

##  Current Project Structure

```
heart-disease-prediction/
│
├── 📄 ROOT LEVEL (Main Entry Points & Config)
│   ├── run.py                              #  Interactive launcher (MAIN ENTRY)
│   ├── requirements.txt                    #  Dependencies (pinned versions)
│   ├── .env                                # ⚠️  SECRETS (Remove before git push)
│   ├── .env.example                        #  Template for .env
│   ├── .gitignore                          #  Git ignore rules
│   └── predictions.db                      #  SQLite DB (auto-generated, ignored)
│
├──  DOCUMENTATION (7 files - NEEDS CONSOLIDATION)
│   ├── README.md                           #  MAIN - 832 lines
│   ├── GITHUB_ACTION_PLAN.md               # NEW - Action steps
│   ├── GITHUB_BEST_PRACTICES.md            # NEW - Detailed guide
│   ├── GITHUB_QUICK_CHECKLIST.md           # NEW - Quick reference
│   ├── PROJECT_ANALYSIS_SUMMARY.md         # NEW - Metrics
│   ├── DATABASE_CONFIG_SUMMARY.md          # 🔴 REDUNDANT
│   ├── DATABASE_GUIDE.md                   # 🔴 REDUNDANT
│   ├── POSTGRESQL_QUICK_START.md           # 🔴 REDUNDANT
│   ├── POSTGRESQL_SETUP.md                 # 🔴 REDUNDANT
│   ├── GITHUB_QUICK_CHECKLIST.md           # (existing)
│   └── Project Description.txt             # Project specs
│
├── 📁 src/ (Core Library)
│   └── hdp/
│       ├── __init__.py
│       ├── config.py                       #  Environment configuration
│       ├── database.py                     #  DATABASE LAYER (616 lines)
│       ├── data_schema.py                  #  Data models
│       ├── inference.py                    #  Model inference pipeline
│       ├── preprocess.py                   #  Data preprocessing
│       └── models/
│           ├── __init__.py
│           ├── base.py                     #  Base model class
│           ├── ann.py                      #  Neural network model
│           ├── logreg.py                   #  Logistic regression
│           ├── random_forest.py            #  Random forest model
│           └── __pycache__/                # (cached, ignored)
│
├── 🎨 app/ (Web Interface)
│   └── streamlit_app.py                    #  MAIN WEB APP (743 lines)
│
├── 🎓 scripts/ (Utilities & Training)
│   ├── README.md                           #  Scripts documentation
│   ├── setup_database.py                   #  .env configuration wizard
│   ├── setup_postgresql.py                 #  PostgreSQL initialization
│   ├── debug/                              # 🆕 Debug utilities folder
│   │   └── README.md                       # Guidelines for debug scripts
│   └── training/
│       ├── __init__.py
│       └── train_models.py                 #  Master training script
│
├──  data/ (Datasets)
│   └── raw/
│       ├── heart.csv                       #  Main dataset (920 rows)
│       ├── heart_sample.csv                #  Test sample
│       └── UCI Dataset/                    # Original UCI files
│           ├── cleve.mod
│           ├── heart-disease.names
│           ├── Index
│           ├── WARNING
│           └── costs/
│
├── 🤖 models/ (Trained Models)
│   ├── ann.keras                           #  Neural Network (TensorFlow)
│   ├── ann.joblib                          #  ANN metadata
│   ├── logreg.joblib                       #  Logistic Regression
│   ├── random_forest.joblib                #  Random Forest
│   ├── preprocessor.joblib                 #  Scaler/Preprocessor
│   └── training_report.json                #  Training metrics
│
├── 📓 notebooks/ (Jupyter)
│   └── 01_data_exploration.ipynb           #  EDA notebook (optional)
│
├── 🧪 tests/ (Unit Tests)
│   ├── test_predictions.py                 #  Model prediction tests
│   └── test_risk_banding.py                #  Risk classification tests
│
├── 🗄️ sql/ (Database Scripts)
│   ├── init_db.sql                         #  MAIN SCHEMA (portable)
│   └── hdp-db-backkup.sql                  # 🔴 Backup (delete)
│
└── .venv/                                  # Virtual environment (ignored)
    └── (Python packages, ignored in git)
```

---

##  File Organization Analysis

### Current Statistics
| Category | Count | Status |
|----------|-------|--------|
| **Python Files** | 15+ |  Well-organized |
| **Data Files** | 20+ |  Properly excluded (processed) |
| **Model Files** | 5 |  Tracked (for reproducibility) |
| **Documentation** | 13 files | ⚠️ Needs consolidation |
| **Tests** | 2 | 🟡 Basic coverage |
| **Configuration** | 3 |  Good |
| **Total (excluding .venv)** | ~60 |  Manageable |

---

## 📋 File-by-File Management Guide

### Core Application Files (DO NOT DELETE)
| File | Purpose | Lines | Status |
|------|---------|-------|--------|
| `src/hdp/database.py` | Database layer | 616 |  Critical |
| `app/streamlit_app.py` | Web interface | 743 |  Critical |
| `scripts/training/train_models.py` | Model training | ~200 |  Critical |
| `src/hdp/inference.py` | ML predictions | ~150 |  Critical |
| `run.py` | Main launcher | 180 |  Important |

### Configuration Files (NEVER DELETE)
| File | Purpose | Action |
|------|---------|--------|
| `.env.example` | Template |  Keep |
| `.env` | Secrets | ⚠️ Remove before git push |
| `.gitignore` | Git rules |  Keep |
| `requirements.txt` | Dependencies |  Keep |

### Documentation Files (CONSOLIDATION NEEDED)
| File | Status | Action |
|------|--------|--------|
| README.md |  KEEP | Main documentation |
| DATABASE_GUIDE.md | 🔴 DELETE | Content → README |
| DATABASE_CONFIG_SUMMARY.md | 🔴 DELETE | Content → README |
| POSTGRESQL_QUICK_START.md | 🔴 DELETE | Content → README |
| POSTGRESQL_SETUP.md | 🔴 DELETE | Content → README |
| **Recommendation** | | Create single `docs/DATABASE_SETUP.md` |

---

##  Recommended Repository Structure (After Cleanup)

```
heart-disease-prediction/
│
├── README.md                          #  Main documentation hub
├── LICENSE                           #  MIT License
├── requirements.txt                  #  Dependencies
├── run.py                            #  Main launcher
├── .env.example                      #  Config template
├── .gitignore                        #  Git rules
│
├── docs/                             # 🆕 Consolidated documentation
│   ├── DATABASE_SETUP.md             # 🆕 (consolidate 4 files into 1)
│   ├── ARCHITECTURE.md               # 🆕 (new - system design)
│   ├── API.md                        # 🆕 (API documentation)
│   └── CONTRIBUTING.md               # 🆕 (contribution guide)
│
├── src/hdp/                          #  Core library
│   ├── config.py
│   ├── database.py
│   ├── inference.py
│   ├── preprocess.py
│   ├── data_schema.py
│   └── models/
│       ├── base.py
│       ├── ann.py
│       ├── logreg.py
│       └── random_forest.py
│
├── app/                              #  Web application
│   └── streamlit_app.py
│
├── scripts/                          #  Utilities
│   ├── setup_database.py
│   ├── setup_postgresql.py
│   ├── training/
│   │   └── train_models.py
│   └── debug/
│       └── (temporary utilities only)
│
├── data/                             #  Datasets
│   └── raw/
│       ├── heart.csv
│       └── heart_sample.csv
│
├── models/                           #  Trained models
│   ├── ann.keras
│   ├── logreg.joblib
│   ├── random_forest.joblib
│   ├── preprocessor.joblib
│   └── training_report.json
│
├── notebooks/                        #  Analysis
│   └── 01_data_exploration.ipynb
│
├── tests/                            #  Unit tests
│   ├── test_predictions.py
│   └── test_risk_banding.py
│
└── sql/                              #  Database
    └── init_db.sql
```

---

##  Directory-by-Directory Management

### `src/hdp/` (Core Library)
**Purpose**: Reusable ML/database components  
**Status**:  Well-organized  

**Key Files**:
- `database.py` - Connection pooling, CRUD operations, schema creation
- `inference.py` - Model loading and prediction
- `config.py` - Environment configuration
- `models/` - Individual model implementations

**Best Practice**: Keep this modular so it can be imported as a package (`pip install -e .`)

---

### `app/` (Web Interface)
**Purpose**: Streamlit user interface  
**Status**:  Single file (simple, good)  

**Current**: `streamlit_app.py` (~700 lines)

**Options**:
-  Keep as single file (current, simple)
- 🆕 Split into multipage app (if grows > 1000 lines)
  ```
  app/
  ├── __init__.py
  ├── main.py              # Home/prediction page
  ├── pages/
  │   ├── results.py       # Results page
  │   ├── model_info.py    # Model explanation
  │   └── history.py       # Prediction history
  └── components/
      ├── forms.py         # Input form component
      └── charts.py        # Visualization component
  ```

---

### `scripts/` (Utilities)
**Purpose**: One-off utilities for setup/testing  
**Status**:  Good organization  

**Current Structure**:
```
scripts/
├── setup_database.py       #  .env wizard
├── setup_postgresql.py     #  PostgreSQL init
├── training/
│   └── train_models.py    #  Training orchestrator
└── debug/                  # 🆕 Non-production utilities
    └── README.md
```

**Best Practice**: Scripts should be:
-  Callable from terminal: `python scripts/setup_database.py`
-  Idempotent (safe to run multiple times)
-  NOT imported by other code (use src/ for that)

---

### `data/` (Datasets)
**Purpose**: Raw and processed data  
**Status**:  Good  

**Current Structure**:
```
data/
├── raw/                    #  Original, immutable
│   ├── heart.csv          # Main dataset
│   └── heart_sample.csv   # Sample
└── UCI Dataset/           # Compressed source
```

**Best Practice**:
-  Track raw data (immutable)
-  Don't track processed data (add to .gitignore)
-  Document data sources in README

**To Add** (already in .gitignore):
```
data/
├── raw/
├── processed/             # Generated by scripts, ignored
└── README.md              # Data documentation
```

---

### `models/` (Trained Models)
**Purpose**: Pre-trained ML models  
**Status**:  Good  

**Current**:
```
models/
├── ann.keras              #  TensorFlow model
├── logreg.joblib          #  Scikit-learn model
├── random_forest.joblib   #  Scikit-learn model
├── preprocessor.joblib    #  Data preprocessor
└── training_report.json   #  Training metrics
```

**Best Practice**:
-  Version models using git tags: `v1.0-models`
-  Document model performance in README
-  Include training date/dataset info
- 🆕 Consider moving to `models/v1/` for multi-version support

**Optional Structure** (if supporting multiple versions):
```
models/
├── v1/
│   ├── ann.keras
│   ├── logreg.joblib
│   └── README.md
└── v2/
    ├── ann.keras
    └── README.md
```

---

### `tests/` (Unit Tests)
**Purpose**: Verification and regression testing  
**Status**: 🟡 Basic coverage  

**Current**:
```
tests/
├── test_predictions.py     #  Model tests
└── test_risk_banding.py   #  Risk mapping tests
```

**To Add**:
```
tests/
├── __init__.py
├── test_predictions.py
├── test_risk_banding.py
├── test_database.py       # 🆕 DB operations
├── test_api.py           # 🆕 Streamlit endpoints
├── fixtures.py           # 🆕 Shared test data
└── conftest.py           # 🆕 Pytest configuration
```

---

### `notebooks/` (Jupyter)
**Purpose**: Exploratory analysis and documentation  
**Status**:  1 notebook (EDA)  

**Current**:
```
notebooks/
└── 01_data_exploration.ipynb
```

**Purpose**: Not required for production - purely educational/exploratory.

**Recommendation**:
-  Keep (good for understanding data)
- 📝 Add notes: "Optional - for development/learning only"

---

### `sql/` (Database Scripts)
**Purpose**: Database schema and initialization  
**Status**:  Good  

**Current**:
```
sql/
├── init_db.sql            #  MAIN SCHEMA (use this)
└── hdp-db-backkup.sql    # 🔴 DELETE (pg_dump backup)
```

**Best Practice**:
-  Keep schema portable (works with PostgreSQL, SQLite, Supabase)
-  Document in `sql/README.md`:
  ```markdown
  # Database Scripts
  
  ## init_db.sql
  - Creates 4 normalized tables
  - Sets up indexes and constraints
  - Grants permissions for hdp_user
  - Run: psql -d hdp -f init_db.sql
  ```

---

## 📝 Documentation Management

### Current Status
You have **4 overlapping database documentation files**:
1. `DATABASE_GUIDE.md` (~640 lines)
2. `DATABASE_CONFIG_SUMMARY.md` (~234 lines)
3. `POSTGRESQL_QUICK_START.md` (~94 lines)
4. `POSTGRESQL_SETUP.md` (~115 lines)

**Problem**: Duplicate content, hard to maintain, confuses users "which one do I read?"

### Recommended Consolidation

**Delete these 4 files** → **Integrate into 1 file**: `docs/DATABASE_SETUP.md`

**Structure** (single file):
```markdown
# Database Setup Guide

## Quick Start (5 min)
- Prerequisites
- SQLite setup (default, no steps needed)
- PostgreSQL setup (3 steps)
- Supabase setup (get connection string)

## Detailed Configuration
- Environment variables
- Connection pooling
- Database options comparison

## Troubleshooting
- Permission denied errors
- Connection timeouts
- Table verification

## Schema Reference
- 4 tables: model_artifacts, model_metrics, patient_inputs, predictions
- Relationships diagram
- Index information
```

---

##  File Naming Conventions

### For Python Files
```
 GOOD:               BAD:
├── config.py        ├── cfg.py
├── database.py      ├── db.py  
├── inference.py     ├── predict.py
├── preprocess.py    ├── prep.py
└── test_models.py   └── test.py
```

### For Markdown Documentation
```
 GOOD:               BAD:
├── README.md        ├── readme.md
├── API.md           ├── api_docs.md
├── ARCHITECTURE.md  ├── arch.md
└── CHANGELOG.md     └── changes.log
```

### For Folders
```
 GOOD:               BAD:
├── src/             ├── source/
├── tests/           ├── test/
├── notebooks/       ├── nb/
├── models/          ├── model_files/
└── scripts/         ├── utilities/
```

---

## 🔧 Repository Configuration Files

### What to Include
```
 .gitignore              Allow Python/IDE ignores
 .env.example            Template for configuration
 .gitattributes          Ensure line ending consistency
 .flake8                 Python linting (optional)
 .pre-commit-config.yaml  Hook for commits (optional)
```

### Current Status
```
 .gitignore              PRESENT - Good coverage
 .env.example            PRESENT - Good
 .gitattributes          MISSING - Recommended
 .flake8                 MISSING - Optional
 .pre-commit-config.yaml MISSING - Optional
```

---

##  File Size Analysis

| File | Size | Status | Action |
|------|------|--------|--------|
| `src/hdp/database.py` | ~616 lines |  Appropriate | Keep as-is |
| `app/streamlit_app.py` | ~743 lines |  Acceptable | Keep; split if > 1000 |
| `scripts/train_models.py` | ~200 lines |  Good | Keep as-is |
| `README.md` | ~832 lines | ⚠️ Long | Consider using `docs/` folder |
| `DATABASE_GUIDE.md` | ~640 lines | 🔴 Redundant | Consolidate |

---

##  Recommended Actions (Priority)

### TIER 1: Critical (Do Now - 30 min)
- [ ] Delete 4 redundant database doc files
- [ ] Create single `docs/DATABASE_SETUP.md`
- [ ] Update `.env` to remove credentials (security)
- [ ] Add `.gitattributes`

### TIER 2: Important (Do This Week - 1 hour)
- [ ] Create `docs/ARCHITECTURE.md` (system design)
- [ ] Create `docs/CONTRIBUTING.md` (contribution guide)
- [ ] Create `sql/README.md` (database documentation)
- [ ] Add `LICENSE` file (MIT)

### TIER 3: Nice-to-Have (After Launch - 2 hours)
- [ ] Split `app/streamlit_app.py` into multipage app
- [ ] Add more comprehensive tests
- [ ] Setup GitHub Actions CI/CD
- [ ] Create version structure for models (`models/v1/`)

---

## 📋 Checklist for Repository Before GitHub Push

**File Organization**:
- [ ] No redundant files
- [ ] All files have clear purpose
- [ ] Proper folder organization
- [ ] No generated files committed
- [ ] `.env` removed from git tracking

**Documentation**:
- [ ] README.md is comprehensive
- [ ] Database docs consolidated (1 file)
- [ ] Architecture documented
- [ ] API documented
- [ ] LICENSE present

**Configuration**:
- [ ] `.gitignore` comprehensive
- [ ] `.gitattributes` present
- [ ] `.env.example` has no secrets
- [ ] No hardcoded credentials anywhere

**Code**:
- [ ] All imports work
- [ ] No circular dependencies
- [ ] Tests pass
- [ ] Code follows naming conventions

---

## Summary: File Management Best Practices

| Best Practice | Current Status | Action |
|---------------|-----------------|--------|
| Clear folder structure |  Good | No change needed |
| Separation of concerns |  Good | No change needed |
| Configuration management |  Good | Add .gitattributes |
| Secret handling | ⚠️ Needs fix | Remove .env, add to .gitignore |
| Documentation | 🟡 Redundant | Consolidate 4 → 1 |
| Testing | 🟡 Basic | Expand coverage |
| Model versioning |  Good | Consider version folders |
| Data management |  Good | Document sources |

---

##  Supporting Files
- See `GITHUB_ACTION_PLAN.md` for push steps
- See `GITHUB_BEST_PRACTICES.md` for detailed explanations
- See `PROJECT_ANALYSIS_SUMMARY.md` for metrics

---

**Generated**: March 2, 2026 | **Project**: Heart Disease Prediction System
````