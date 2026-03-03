````markdown
# File & Repository Management Strategy

> **Purpose**: How to organize, maintain, and scale your project repository

---

##  Your Project Organization Goals

### Current Strengths 
1. **Clear separation of concerns** - src/, app/, scripts/ are well-defined
2. **Modular design** - Each component has a clear purpose
3. **Configuration management** - Uses environment variables properly
4. **Data management** - Raw data tracked, processed data ignored
5. **Model reproducibility** - Trained models tracked in repo

### Areas for Improvement 
1. **Documentation sprawl** - 4 files covering same topic
2. **Secret safety** - `.env` contains credentials
3. **Missing architecture docs** - No system design overview
4. **File naming** - Some inconsistency in naming patterns

---

##  Current File Inventory

### By Type
```
Python Files:           15+  (src/, app/, scripts/, tests/)
Documentation:          13   (too many - consolidate to 5-6)
Configuration:          3    (.env, .gitignore, requirements.txt)
Data Files:             20+  (raw data, excluded generated files)
Model Files:            5    (trained models, kept for reproducibility)
Test Files:             2    (basic coverage)
Database Scripts:       2    (init_db.sql, backup)
────────────────────────────
Total Tracked Files:    ~80  (excluding .venv)
```

### By Directory (Recommended Breakdown)
| Directory | Files | Purpose | Size |
|-----------|-------|---------|------|
| `src/` | 15 | Core library | ~2000 LOC |
| `app/` | 1 | Web interface | ~750 LOC |
| `scripts/` | 3 | Utilities | ~500 LOC |
| `tests/` | 2 | Unit tests | ~300 LOC |
| `data/` | 10 | Datasets | ~50 KB |
| `models/` | 5 | ML models | ~5 MB |
| `docs/` | 4 | Documentation | TBD |
| `sql/` | 2 | DB schema | ~2 KB |
| `notebooks/` | 1 | Analysis | Optional |

---

## 📁 File Management Rules

### Rule 1: Source Code Location
```
 Use src/hdp/            For reusable code (importable)
 Use app/                For application-specific code
 Use scripts/            For one-off utilities (not imported)
 DON'T mix code in root   (except run.py launcher)
```

**Why**: Allows `pip install -e .` for development mode

### Rule 2: Configuration Files
```
 Use .env.example        Public template
 Use .env                Local (in .gitignore)
 Use src/hdp/config.py   Code-based config
 DON'T hardcode values   Use os.getenv()
```

### Rule 3: Data Management
```
 Track in git            Raw data (immutable source)
 Track in git            Data schemas, documentation
 Ignore (.gitignore)     Generated/processed data
 Ignore (.gitignore)     Downloaded data
 DON'T commit             Large files > 100MB
```

**Example .gitignore entry**:
```
data/processed/          # Generated data
data/*.db               # Databases
predictions.db         # Local SQLite
*.csv.bak             # Backups
```

### Rule 4: Model Files
```
 Track in git            Trained models (reproducibility)
 Track in git            Training weights, parameters
For large repos         Consider DVC (Data Version Control)
 Document               Training date, dataset, metrics
```

### Rule 5: Documentation
```
 Use README.md            Overview, quick start
 Use docs/                Detailed guides
 Use docstrings           In code comments
 DON'T overload README    Keep to ~200 lines for quick start
```

**Structure**:
```
docs/
├── ARCHITECTURE.md      System design, data flow
├── DATABASE_SETUP.md    DB configuration (consolidated)
├── API.md              API documentation
├── CONTRIBUTING.md     Contribution guidelines
└── CHANGELOG.md        Version history
```

---

##  File Lifecycle Management

### Creating New Files
**Question**: Should this file be added to the repository?

| File Type | Track in Git | Rule |
|-----------|-------------|------|
| Source code |  YES | Always track |
| Tests |  YES | Always track |
| Documentation |  YES | Always track |
| Config template |  YES | Track .example |
| Config (actual) |  NO | Add to .gitignore |
| Generated data |  NO | Add to .gitignore |
| Logs |  NO | Add to .gitignore |
| IDE settings |  NO | Add to .gitignore |
| Machine-specific |  NO | Add to .gitignore |

### Adding to Repository
```bash
# 1. Create in appropriate folder
new_file.py

# 2. Make sure it's not ignored
git status  # Should appear as "Untracked files"

# 3. Add and commit
git add new_file.py
git commit -m "Add new_file for [purpose]"

# 4. Push
git push origin main
```

### Deleting Old Files
```bash
# 1. Remove locally
rm old_file.py

# 2. Stop tracking in git
git rm old_file.py
git commit -m "Remove old_file (replaced by new_file)"

# 3. Push
git push origin main
```

### Moving/Renaming Files
```bash
# Use git mv to preserve history
git mv old_location.py new_location.py
git commit -m "Move file from old_location to new_location"
git push origin main
```

---

##  Repository Structure as Code

### Use Case 1: Single Developer (Current)
```
heart-disease-prediction/
├── README.md              # Main guide
├── requirements.txt       # Dependencies
├── run.py                # Launcher
│
├── src/hdp/              # Library
├── app/                  # Web app
├── scripts/              # Utilities
├── tests/                # Tests
├── data/                 # Datasets
├── models/               # Trained models
├── sql/                  # Database
└── docs/                 # Docs
```
 Good for teams ≤ 5 people

---

### Use Case 2: Growing Team (Scalable)
```
heart-disease-prediction/
│
├── README.md
├── requirements.txt
│
├── .github/
│   ├── workflows/        # CI/CD pipelines
│   └── ISSUE_TEMPLATE/   # Issue templates
│
├── src/hdp/
│   ├── api/             # API endpoints (new)
│   ├── models/
│   ├── database.py
│   └── utils/
│
├── config/
│   ├── settings.py      # App configuration
│   ├── logging.yml      # Logging config
│   └── database.yml     # DB config
│
├── app/
│   ├── pages/           # Multi-page app
│   └── components/      # Reusable components
│
├── scripts/
├── tests/
├── data/
├── models/
├── docs/
│   ├── dev/             # Developer docs
│   └── user/            # User guides
│
└── tools/               # Build, deploy tools
    ├── Dockerfile
    ├── docker-compose.yml
    └── deploy.sh
```
 Good for teams > 5 people

---

##  Repository Metrics & Health

### Recommended Metrics to Track
```
Files per directory:           ≤ 20  (improves navigation)
Python files per module:       ≤ 10  (improves maintainability)
Documentation per section:     ≤ 100 lines  (improves readability)
Test coverage:                 ≥ 60%
Code duplication:              ≤ 5%
```

### Current Project Health
| Metric | Current | Recommendation | Status |
|--------|---------|-----------------|--------|
| Files per dir | ~15 | ≤20 |  Good |
| Code organization | Modular | Maintain |  Good |
| Documentation | 13 files | 5-6 files | 🟡 Fix |
| Test coverage | ~30% | ≥60% | 🔴 Expand |
| Code duplication | ~5% | ≤5% |  Good |

---

##  Git Workflow for File Management

### Standard Workflow
```bash
# 1. Pull latest changes
git pull origin main

# 2. Create feature branch
git checkout -b feature/add-new-feature

# 3. Make changes (add/edit/delete files)
# ... edit files ...

# 4. Stage changes
git add src/file.py tests/test_file.py

# 5. Check what you're committing
git status
git diff --cached   # Show changes before committing

# 6. Commit with clear message
git commit -m "Add feature: brief description"

# 7. Push to remote
git push origin feature/add-new-feature

# 8. Submit pull request
# (On GitHub: Create PR, describe changes, request review)

# 9. After review approval
git checkout main
git pull origin main
git merge feature/add-new-feature
git push origin main
```

### Commit Message Guidelines
```
 GOOD:
  "Add database connection pooling configuration"
  "Fix: Remove redundant database documentation files"
  "Refactor: Split streamlit_app.py into modules"

 BAD:
  "fixed stuff"
  "changes"
  "update"
```

---

##  File Maintenance Checklist

### Weekly
- [ ] Review untracked files: `git status`
- [ ] Delete temporary/debug files
- [ ] Update documentation for recent changes

### Monthly
- [ ] Check file sizes: `git ls-files -z | xargs -0 du -h | sort -rh`
- [ ] Remove old test files/fixtures
- [ ] Clean up debug/ folder
- [ ] Update CHANGELOG.md

### Quarterly
- [ ] Review and reorganize large folders
- [ ] Consolidate similar files
- [ ] Update documentation structure
- [ ] Archive old branches

### Annually
- [ ] Full repository restructure review
- [ ] Consider monorepo vs. multiple repos
- [ ] Update version/release strategy
- [ ] Plan scaling for next year

---

##  Scaling Your Repository

### Stage 1: Single Developer (Current - Now)
-  Simple structure
-  All code in one repo
- 📝 Basic documentation
- ⏱️ Estimated files: 50-100

### Stage 2: Small Team (3-5 people - 6 months)
- Separate API/frontend modules
- Add GitHub Actions CI/CD
- Setup code review process
- ⏱️ Estimated files: 150-200

### Stage 3: Growing Team (5+ people - 1 year)
- Multi-module architecture
- API versioning
- Comprehensive testing
- Separate dev/prod configs
- ⏱️ Estimated files: 250+

---

## ✨ Best Practices Summary

### Do's 
-  Keep each file to single responsibility
-  Use consistent naming conventions
-  Document why, not just what
-  Version your trained models
-  Track dataset sources
-  Use meaningful commit messages
-  Keep README focused on quick start
-  Organize docs in separate folder

### Don'ts 
-  Mix code with data
-  Hardcode configuration values
-  Commit environment files (.env)
-  Store large files in git (> 100MB)
-  Use vague file names (util.py, helper.py)
-  Duplicate documentation
-  Store generated files
-  Leave debugging code

---

##  Quick Wins (Next 30 Days)

1. **Week 1**: Delete 4 redundant database files (5 min)
2. **Week 1**: Create `docs/DATABASE_SETUP.md` (15 min)
3. **Week 2**: Add `.gitattributes` (5 min)
4. **Week 2**: Create `docs/ARCHITECTURE.md` (30 min)
5. **Week 3**: Add more tests to reach 50% coverage (2 hours)
6. **Week 4**: Setup GitHub Actions CI/CD (1 hour)

**Total**: ~4 hours for significant improvements

---

##  Related Documentation
- **GITHUB_ACTION_PLAN.md** - Steps to push to GitHub
- **GITHUB_BEST_PRACTICES.md** - Detailed guidelines
- **PROJECT_ANALYSIS_SUMMARY.md** - Current metrics
- **REPOSITORY_STRUCTURE.md** - Directory breakdown

---

## Questions About Specific Files?

**How much should src/hdp/database.py be?**  
> Current 616 lines is good. Consider splitting only if > 1000 lines.

**Should I track preprocessor.joblib?**  
> Yes, it's needed for inference and reproducibility.

**Can I delete old model files?**  
> Only if documented in git history. Version them: `models/v1/`, `models/v2/`

**How to handle confidential data?**  
> Never commit; use `.env` for credentials, encrypted configs for sensitive data.

---

**Last Updated**: March 2, 2026  
**Status**: Ready for GitHub submission
````