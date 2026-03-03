# Path and Portability Framework

This document explains how the project handles file paths to ensure it works on any machine, operating system, and directory structure.

## Problem Statement

A typical issue when sharing Python projects:
- **Absolute paths break portability** (e.g., `C:\Users\MyName\Projects\...`)
- **Working directory assumptions fail** (e.g., running from wrong folder crashes imports)
- **OS differences cause errors** (e.g., Windows `\` vs Unix `/`)

This project solves all three problems automatically.

## Solution: Relative Path Framework

### Core Principle

**All paths are computed relative to the project root** using `pathlib.Path` and calculated from `__file__` location.

### Project Structure

```
heart-disease-prediction/           ← PROJECT ROOT
├── run.py                          ← Entry point (Path root is same dir)
├── app/
│   └── streamlit_app.py            ← 1 level deep (parents[1] = root)
├── src/
│   └── hdp/                        ← 2 levels deep (parents[2] = root)
│       └── models/                 ← 3 levels deep (parents[3] = root)
├── scripts/                        ← 1 level deep (parents[1] = root)
│   └── database_tests/             ← 2 levels deep (parents[2] = root)
└── tests/                          ← 1 level deep (parents[1] = root)
```

## Path Setup Patterns

### Pattern 1: Calculate Project Root from __file__

Every module computes the project root based on its location:

```python
from pathlib import Path

# File location: app/streamlit_app.py (1 level deep)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
# Result: /path/to/heart-disease-prediction/

# File location: src/hdp/config.py (2 levels deep)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Result: /path/to/heart-disease-prediction/

# File location: src/hdp/models/random_forest.py (3 levels deep)
PROJECT_ROOT = Path(__file__).resolve().parents[3]
# Result: /path/to/heart-disease-prediction/
```

### Pattern 2: Add Project Root to sys.path

```python
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
```

This allows subsequent imports to find the `src` package:
```python
from src.hdp.config import DATABASE_URL  # Works from anywhere
```

### Pattern 3: Use PROJECT_ROOT for All File Access

```python
# Data file
data_path = PROJECT_ROOT / "data" / "raw" / "heart.csv"
df = pd.read_csv(data_path)

# Model file
model_path = PROJECT_ROOT / "models" / "random_forest.joblib"
model = joblib.load(model_path)

# Config file
config_path = PROJECT_ROOT / ".env"
load_dotenv(config_path)
```

This works from **any directory**, on **any OS**, on **any machine**!

## File-by-File Path Setup

### Entry Points

| File | Location | Pattern | Example |
|------|----------|---------|---------|
| `run.py` | Root | `.parent` | `run.py` is already root |
| `app/streamlit_app.py` | `app/` | `.parents[1]` | Go up 1 level |
| `scripts/setup_database.py` | `scripts/` | Smart detection | Looks for `src/hdp/` marker |

### Source Modules

| File | Location | Pattern | Used By |
|------|----------|---------|---------|
| `src/hdp/config.py` | `src/hdp/` | `.parents[2]` | All internal imports |
| `src/hdp/inference.py` | `src/hdp/` | `.parents[2]` | Model loading |
| `src/hdp/models/random_forest.py` | `src/hdp/models/` | `.parents[3]` | Direct execution |

### Test Files

| File | Location | Pattern | Reason |
|------|----------|---------|--------|
| `tests/test_predictions.py` | `tests/` | `.parents[1]` | Runs from anywhere |
| `tests/test_risk_banding.py` | `tests/` | `.parents[1]` | Standalone execution |
| `scripts/database_tests/test_database_module.py` | `scripts/database_tests/` | `.parents[2]` | Correct depth |

## Cross-Platform Compatibility

### Automatic Path Conversion

`pathlib.Path` automatically handles OS differences:

```python
# Write this once, works everywhere:
path = PROJECT_ROOT / "data" / "raw" / "heart.csv"

# Becomes:
# Windows: C:\Users\...\heart-disease-prediction\data\raw\heart.csv
# Linux:   /home/.../heart-disease-prediction/data/raw/heart.csv
# Mac:     /Users/.../heart-disease-prediction/data/raw/heart.csv
```

### Always Use pathlib, Never Use String Paths

❌ **Bad** (breaks on other OS):
```python
path = f"models\\random_forest.joblib"  # Works on Windows only
pd.read_csv("data/raw/heart.csv")  # Works on Linux only
```

✅ **Good** (works everywhere):
```python
path = PROJECT_ROOT / "models" / "random_forest.joblib"
df = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "heart.csv")
```

## Working Directory Independence

### The Problem

Running from different directories breaks absolute paths:

```bash
# This works (in project root):
python run.py

# This breaks (from parent directory):
cd ..
python heart-disease-prediction/run.py  # ModuleNotFoundError!
```

### The Solution

All imports use absolute paths computed from `__file__`:

```python
# Anywhere in streamlit_app.py, this line:
from src.hdp.config import DATABASE_URL

# Works because:
1. Line 1 computes: PROJECT_ROOT = Path(__file__).resolve().parents[1]
2. Line 2 adds PROJECT_ROOT to sys.path
3. Python can find src/hdp/config.py relative to PROJECT_ROOT
4. Works from ANY working directory!
```

### Demonstration

```bash
# All of these work:
python run.py
python ./run.py
python app/streamlit_app.py                    # ✓ If app.py handles its own path
cd /tmp && python /full/path/to/run.py        # ✓ Works from anywhere
```

## Environment Variables (.env)

The `.env` file is loaded using pathlib, not string paths:

```python
# In src/hdp/config.py:
from dotenv import load_dotenv

env_file = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_file)

# Works from any directory because path is absolute
```

If `.env` doesn't exist, the app falls back to defaults:

```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./predictions.db"  # Fallback (creates in project root)
)
```

## Database File Paths

### SQLite (Local Database)

```python
# In src/hdp/config.py:
DATABASE_URL = "sqlite:///./predictions.db"

# SQLAlchemy interprets this as:
# - Relative to working directory: ./predictions.db
# - But since we compute PROJECT_ROOT, we can override:
# - DATABASE_URL = f"sqlite:///{PROJECT_ROOT}/predictions.db"
```

**Current behavior:** Stores in working directory  
**Best practice:** Always run from project root

### PostgreSQL (Remote Database)

```python
DATABASE_URL = "postgresql://user:pass@localhost:5432/hdp"

# Completely OS-independent - no local paths involved
```

## Relative vs Absolute Paths

### What We Use

✅ **Relative paths computed from `__file__`** (this project)
```python
config_path = Path(__file__).resolve().parents[2] / "src/hdp/config.py"
```

### What We Avoid

❌ **Hardcoded absolute paths** (breaks on different machines)
```python
config_path = Path("C:/Users/John/Projects/heart-disease/config.py")
```

❌ **Relative to os.getcwd()** (breaks when running from different directory)
```python
config_path = Path("src/hdp/config.py")  # Assumed from project root!
```

❌ **__file__ without resolve() and parents** (unpredictable)
```python
config_path = Path(__file__) / "../../config.py"  # Fragile!
```

## Verification

### Test Path Calculation

```bash
# From project root:
python -c "from pathlib import Path; print(Path('app/streamlit_app.py').resolve().parent.parent)"
# Output: /path/to/heart-disease-prediction

# From anywhere:
python scripts/setup_database.py
# Works because setup_database.py computes its own PROJECT_ROOT
```

### Inspect sys.path

```bash
python -c "import sys; print('\\n'.join(sys.path))"
# First entry should be PROJECT_ROOT
```

## Adding New Files

### Checklist for New Python Files

When adding a new file to the project, ensure:

1. **Compute PROJECT_ROOT correctly** based on file location:
   ```
   File depth → parents[N] where N = depth
   src/hdp/mymodule.py (depth=2) → parents[2]
   src/hdp/models/mytrainer.py (depth=3) → parents[3]
   ```

2. **Add to sys.path if importing from src**:
   ```python
   if str(PROJECT_ROOT) not in sys.path:
       sys.path.insert(0, str(PROJECT_ROOT))
   ```

3. **Use PROJECT_ROOT for all file access**:
   ```python
   df = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "heart.csv")
   ```

4. **Test from different working directories**:
   ```bash
   cd /tmp
   python /path/to/heart-disease-prediction/app/streamlit_app.py
   ```

## Troubleshooting

### Error: ModuleNotFoundError: No module named 'src'

**Cause:** sys.path not set up correctly  
**Fix:** Ensure file has:
```python
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[N]  # Correct N
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
```

### Error: FileNotFoundError: models/random_forest.joblib

**Cause:** Using relative path without PROJECT_ROOT  
**Fix:** Use:
```python
model_path = PROJECT_ROOT / "models" / "random_forest.joblib"
```

Not:
```python
model_path = Path("models/random_forest.joblib")
```

### Paths Work from One Directory but Not Another

**Cause:** relying on os.getcwd() or relative imports  
**Fix:** Always compute from __file__ and use PROJECT_ROOT:
```python
# Works everywhere:
config = PROJECT_ROOT / "src/hdp/config.py"

# Only works from project root:
config = Path("src/hdp/config.py")
```

## Summary

| Principle | Benefit | Example |
|-----------|---------|---------|
| **Compute from __file__** | Works from any directory | `Path(__file__).resolve()` |
| **Add to sys.path** | Enables package imports | `sys.path.insert(0, str(PROJECT_ROOT))` |
| **Use pathlib** | Cross-platform paths | `Path / "subdir" / "file.txt"` |
| **Use PROJECT_ROOT** | Single source of truth | `PROJECT_ROOT / "data" / "raw"` |
| **Avoid os.getcwd()** | Don't assume working directory | ❌ Don't use |

Following these patterns ensures your code works for **every user, on every machine, in every directory**.

---

**Version:** 1.0  
**Updated:** March 2026  
**Tested On:** Windows, Linux, macOS
