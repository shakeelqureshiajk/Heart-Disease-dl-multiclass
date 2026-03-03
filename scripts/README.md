# Scripts Directory

This folder contains utility scripts for the Heart Disease Prediction project.

## Folder Structure

```
scripts/
├── training/                   # Model training scripts
│   └── train_models.py        # Master script to train all models
├── database_tests/            # Database testing scripts
│   ├── test_database_module.py       # Test database connection & setup
│   ├── test_database_predictions.py  # Test save/retrieve operations
│   └── test_db_connection.py         # Legacy PostgreSQL connection test
├── debug/                     # Optional debugging/inspection utilities
│   └── (add temporary analysis scripts here)
└── README.md                  # This file
```

## Quick Commands

### Training

**Train all models:**
```bash
# From project root
python scripts/training/train_models.py
```

This will train:
- Logistic Regression
- Random Forest
- Neural Network (ANN)

All models are saved to `models/` folder.

### Database Testing

**Test database connection and table creation:**
```bash
python scripts/database_tests/test_database_module.py
```

**Test prediction save/retrieve:**
```bash
python scripts/database_tests/test_database_predictions.py
```

**Test PostgreSQL connection (legacy):**
```bash
python scripts/database_tests/test_db_connection.py
```

## 📝 Script Descriptions

### Training Scripts

**`training/train_models.py`**
- Master training script
- Trains all 3 models sequentially
- Uses merged dataset (920 rows)
- Saves models to `models/` folder
- Generates training report

### Database Testing Scripts

**`database_tests/test_database_module.py`**
- Tests database connectivity
- Verifies table creation
- Checks database type detection
- Tests all core database functions

**`database_tests/test_database_predictions.py`**
- Tests saving predictions to database
- Tests retrieving predictions as DataFrame
- Tests prediction statistics queries
- Validates data integrity

**`database_tests/test_db_connection.py`**
- Legacy PostgreSQL connection tester
- Checks PostgreSQL server connectivity
- Displays database version
- Validates credentials

### Debug Scripts

**`debug/`**
- Place temporary analysis scripts here (feature inspection, quick experiments)
- Not required for runtime or deployment
- Keep submission package clean by excluding unnecessary one-off scripts

### Root-Level Setup Scripts (outside this folder)

**`run.py`**
- Interactive launcher for common tasks

**`setup_database.py`**
- `.env` setup wizard for SQLite/PostgreSQL/Supabase

**`setup_postgresql.py`**
- PostgreSQL initialization and schema verification

**`reset_postgresql_db.py`**
- Destructive database reset and privilege repair tool

## Usage Examples

### Train Specific Model
```python
# Run individual model training
python -m src.hdp.models.logreg
python -m src.hdp.models.random_forest
python -m src.hdp.models.ann
```

### Custom Database Test
```python
from pathlib import Path
import sys

# Add project to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.hdp.database import test_connection, get_db_info

# Test connection
if test_connection():
    print("[OK] Database connected")
    print(get_db_info())
```

## Requirements

All scripts use the main project dependencies from `requirements.txt`:
- SQLAlchemy
- pandas
- python-dotenv
- psycopg2-binary (for PostgreSQL)

Make sure your virtual environment is activated:
```bash
.\.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

## Configuration

Scripts automatically use configuration from:
- `src/hdp/config.py` - Project configuration
- `.env` - Database credentials (if exists)
- `.env.example` - Template for database config

## Running All Tests

To run all database tests:
```bash
# Test connection & setup
python scripts/database_tests/test_database_module.py

# Test predictions
python scripts/database_tests/test_database_predictions.py
```

Expected output:
```
[OK] Connection successful
[OK] Table created/verified
[OK] Predictions saved
[OK] All tests passing
```

## Output Locations

**Training outputs:**
- Models: `models/*.joblib`, `models/*.keras`
- Reports: `models/training_report.json`

**Test outputs:**
- Database file: `predictions.db` (if using SQLite)
- Test results: Console output

## Troubleshooting

**Import errors:**
- Make sure you're in the project root directory
- Scripts automatically add project root to Python path

**Database errors:**
- Check `.env` file exists and is configured
- Run `python scripts/database_tests/test_database_module.py`
- See `DATABASE_GUIDE.md` for detailed troubleshooting

**Training errors:**
- Ensure data files exist in `data/raw/`
- Check virtual environment is activated
- Install requirements: `pip install -r requirements.txt`
