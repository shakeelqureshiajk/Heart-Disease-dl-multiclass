````markdown
# GitHub Pre-Push Checklist

**Time to Complete**: 30 minutes (critical only) to 2 hours (all improvements)

---

## 🔴 CRITICAL (Do These First)

### Step 1: Remove .env from Git History
```bash
# Check current status
git status

# Remove .env from git tracking (NOT from your filesystem)
git rm --cached .env
git commit -m "Remove .env with credentials from git tracking"

# Verify it's removed from tracking
git status  # .env should now be "untracked"

# Optional: Double-check no secrets in history
git log --all -p -S "hdp_pass" | head  # Should return nothing
```

### Step 2: Update .gitignore
Verify `.gitignore` has these entries:
```
.env
predictions.db
training_log.txt
.streamlit/
```

### Step 3: Consolidate Database Documentation
```bash
# Keep this file:
docs/DATABASE_SETUP.md

# Delete these files:
rm DATABASE_CONFIG_SUMMARY.md
rm DATABASE_GUIDE.md  (move essential content to docs/)
rm POSTGRESQL_QUICK_START.md
rm POSTGRESQL_SETUP.md
```

---

## 🟡 IMPORTANT (Strongly Recommended)

### Step 4: Add Missing Files
```bash
# Create LICENSE
echo "MIT License" > LICENSE
echo "Copyright (c) 2026 Shakeel Ahmed" >> LICENSE

# Create docs/ARCHITECTURE.md
mkdir -p docs
# (Add architecture documentation - see GITHUB_BEST_PRACTICES.md)

# Create .gitattributes
echo "* text=auto" > .gitattributes
```

### Step 5: Update README
Add database setup instructions to README.md Quick Start section (see GITHUB_BEST_PRACTICES.md for exact text)

---

## 🟢 NICE-TO-HAVE (Optional Improvements)

### Step 6: Add GitHub Actions (optional)
```bash
mkdir -p .github/workflows
# Create .github/workflows/tests.yml (see GITHUB_BEST_PRACTICES.md)
```

### Step 7: Add pre-commit hooks (optional)
```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml (see GITHUB_BEST_PRACTICES.md)
pre-commit install
```

---

##  Final Verification

Run these commands before pushing:

```bash
# 1. Check git status - should NOT show .env
git status

# 2. Verify critical files exist
ls .env.example       #  Should exist
ls LICENSE            #  Should exist
ls README.md          #  Should exist

# 3. Run tests
pytest tests/ -v

# 4. Check for any remaining secrets
git log -p --all | grep -i "password\|api_key\|secret" | head

# 5. If all clear, push!
git add .
git commit -m "Prepare for GitHub submission"
git push origin main
```

---

## 📋 Order of Execution

**Recommended sequence**:

1.  Step 1: Remove .env from git tracking (CRITICAL)
2.  Step 2: Verify .gitignore (CRITICAL)
3.  Step 3: Add LICENSE file (5 min)
4.  Step 4: Add CONTRIBUTING.md (optional, 5 min)
5.  Step 5: Delete redundant docs (5 min)
6.  Step 6: Update README (10 min)
7.  Verify everything with `git status`
8.  Push to GitHub

---

## 🚨 If Secrets Leaked to GitHub

If credentials appear in git history, follow official GitHub guide:
https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository

Quick fix:
```bash
# Using BFG Repo-Cleaner (easiest)
bfg --delete-files .env

# Or using git filter-branch (harder)
git filter-branch --tree-filter 'rm -f .env' HEAD
```

---

## Questions?

See full guide: `GITHUB_BEST_PRACTICES.md`

Good luck! 
````