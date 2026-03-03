# Contributing Guide

> **Welcome!** Guidelines for contributing to the Heart Disease Prediction System

---

##  How to Contribute

### Bug Reports
Found a bug? Help us fix it!

1. **Check existing issues** - Is it already reported?
2. **Create new issue** with:
   - Clear title
   - Description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment info (OS, Python version)

### Feature Requests
Have an idea? We'd love to hear it!

1. **Open issue** with label `enhancement`
2. **Describe the feature**:
   - What problem does it solve?
   - Why is it valuable?
   - How would you implement it?

### Code Contributions
Want to contribute code?

**Fork & Clone**:
```bash
git clone https://github.com/YOUR_USERNAME/heart-disease-prediction.git
cd heart-disease-prediction
git checkout -b feature/your-feature-name
```

**Make Changes**:
```bash
# 1. Edit files in src/hdp/, app/, or scripts/
# 2. Add tests in tests/
# 3. Update documentation

# 4. Run tests
pytest tests/ -v

# 5. Check code quality
flake8 src/ app/
```

**Create Pull Request**:
```bash
git push origin feature/your-feature-name
# Then open PR on GitHub
```

**PR Requirements**:
-  Code follows project style
-  Tests pass (`pytest tests/`)
-  Documentation updated
-  No breaking changes (or documented)

---

## 📋 Development Setup

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/heart-disease-prediction.git
cd heart-disease-prediction
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate      # Linux/Mac
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
pip install pytest flake8  # Development tools
```

### 4. Configure Database
```bash
python scripts/setup_database.py
# Select option 1 (SQLite) for development
```

### 5. Run Tests
```bash
pytest tests/ -v
```

### 6. Start Development
```bash
python run.py
# Select option 2: Run Streamlit app
```

---

##  Project Structure

### Source Code (`src/hdp/`)
- `config.py` - Configuration management
- `database.py` - Database operations
- `inference.py` - Model predictions
- `preprocess.py` - Data preprocessing
- `models/` - Model implementations

### Application (`app/`)
- `streamlit_app.py` - Web interface

### Scripts (`scripts/`)
- `setup_database.py` - Configuration
- `setup_postgresql.py` - PostgreSQL init
- `training/train_models.py` - Model training

### Tests (`tests/`)
- `test_predictions.py` - Model tests
- `test_risk_banding.py` - Risk mapping tests

### Documentation (`docs/`)
- `DATABASE_SETUP.md` - Database guide
- `ARCHITECTURE.md` - System design

---

## 💻 Coding Standards

### Style Guide
Follow **PEP 8** Python standards:
```python
#  Good
def calculate_risk_band(probability: float) -> str:
    """Map probability to risk category."""
    if probability < 0.33:
        return "Low"
    elif probability < 0.67:
        return "Medium"
    else:
        return "High"

#  Bad
def calc_risk(prob):
    if prob<0.33: return "Low"
    elif prob<0.67: return "Medium"
    else: return "High"
```

### Comments & Docstrings
```python
#  Good
def predict_one(features: dict) -> dict:
    """
    Generate prediction for single patient.
    
    Args:
        features: Patient clinical parameters (13 features)
        
    Returns:
        dict with keys:
            - probability: Prediction confidence (0-1)
            - risk_band: Low/Medium/High
            - model: Model used (ANN/RF/LogReg)
    """

#  Bad
def predict(x):
    # predict something
    return result
```

### Variable Naming
```
 patient_age, risk_probability, model_version
 pAge, rp, mv
```

---

## 🧪 Testing Requirements

### Before Submitting PR:
```bash
# 1. Run all tests
pytest tests/ -v

# 2. Check code quality
flake8 src/ app/ scripts/

# 3. Test database functionality
python run.py  # Test DB connection

# 4. Manual testing
streamlit run app/streamlit_app.py
```

### Adding New Tests:
```python
# tests/test_my_feature.py
import pytest
from src.hdp.my_module import my_function

def test_my_function():
    """Test my_function with expected inputs."""
    result = my_function(input_value)
    assert result == expected_value

def test_my_function_edge_case():
    """Test edge cases."""
    with pytest.raises(ValueError):
        my_function(invalid_input)
```

---

## 📝 Documentation Standards

### For Code Changes:
1. Update function docstrings
2. Update README section if user-facing
3. Update ARCHITECTURE.md if major changes
4. Add examples in docstring

### For New Features:
1. Create docs/FEATURE_NAME.md
2. Update README.md (especially Quick Start)
3. Add docstrings to all functions
4. Document database schema changes

---

##  Git Workflow

### Commit Messages
```
 GOOD:
  "Add neural network model with dropout regularization"
  "Fix: Remove unused database imports"
  "Docs: Update DATABASE_SETUP.md troubleshooting section"

 BAD:
  "fix bug"
  "update code"
  "changes"
```

### Branch Naming
```
 GOOD:
  feature/add-ensemble-voting
  bugfix/fix-database-connection-leak
  docs/update-architecture-guide
  perf/optimize-model-inference

 BAD:
  my-branch
  fix1
  temp-changes
```

### Pull Request Checklist
- [ ] Branch created from `main`
- [ ] All commits have clear messages
- [ ] Tests pass locally
- [ ] Code follows PEP 8
- [ ] Documentation updated
- [ ] No sensitive data in commits
- [ ] PR description explains changes

---

##  Areas for Contribution

### Good First Issues (Beginner)
- [ ] Add type hints to functions
- [ ] Improve error messages
- [ ] Expand test coverage
- [ ] Update documentation
- [ ] Add code comments

### Medium Issues
- [ ] Refactor streamlit_app.py into modules
- [ ] Add more comprehensive tests
- [ ] Optimize model inference
- [ ] Add new visualization charts
- [ ] Implement model versioning

### Advanced Issues
- [ ] Build REST API
- [ ] Setup CI/CD pipeline (GitHub Actions)
- [ ] Implement caching layer
- [ ] Add Docker containerization
- [ ] Setup database migrations
- [ ] Implement model retraining pipeline

---

##  Learning Resources

### Python Best Practices
- PEP 8 Style Guide: https://pep8.org
- Real Python: https://realpython.com
- Hitchhiker's Guide to Python: https://docs.python-guide.org

### Machine Learning
- TensorFlow/Keras: https://www.tensorflow.org
- scikit-learn: https://scikit-learn.org
- Papers: https://arxiv.org

### Databases
- SQLAlchemy: https://sqlalchemy.org
- PostgreSQL: https://www.postgresql.org
- Supabase: https://supabase.com

### Web Development
- Streamlit: https://docs.streamlit.io
- Plotly: https://plotly.com/python

---

## 💡 Tips for Contributors

### Before You Start Coding
1. Open an issue to discuss your idea
2. Get feedback before major changes
3. Check if similar PRs exist
4. Read ARCHITECTURE.md

### While Coding
1. Keep commits small and focused
2. Test frequently
3. Follow existing code patterns
4. Ask questions via comments

### Before Submitting PR
1. Rebase on latest main
2. Squash related commits
3. Update documentation
4. Run full test suite
5. Self-review your changes

### After PR Submission
1. Respond to reviewer comments
2. Make requested changes
3. Dont take feedback personally
4. Ask for clarification if needed

---

## 🤝 Code of Conduct

- **Be Respectful** - Treat all contributors with respect
- **Be Inclusive** - Welcome contributions from everyone
- **Be Constructive** - Provide helpful feedback
- **Be Professional** - Keep discussions focused and productive

---

## ❓ Questions?

- **Issue Tracker**: Open GitHub issue
- **Discussions**: Use GitHub Discussions
- **Documentation**: See [docs/](./docs/) folder
- **Architecture**: See [ARCHITECTURE.md](./ARCHITECTURE.md)

---

## 🎉 Recognition

Contributors will be:
-  Added to CONTRIBUTORS.md file
-  Credited in releases
-  Listed in README (if desired)

---

## 📋 Contribution Checklist

Before submitting your PR:

- [ ] Feature implemented & working
- [ ] Tests written & passing
- [ ] Code follows PEP 8 style
- [ ] Docstrings added
- [ ] Documentation updated
- [ ] No sensitive data leaked
- [ ] PR description is clear
- [ ] Commit messages are descriptive
- [ ] Reviewed own changes first
- [ ] All tests pass: `pytest tests/ -v`

---

##  Happy Contributing!

Thank you for contributing to making heart disease prediction more accessible!

---

**Version**: 1.0  
**Last Updated**: March 2, 2026  
**Status**: Active & Welcoming Contributors
