# Database Setup Guide

> Comprehensive guide for configuring your database (SQLite, PostgreSQL, or Supabase)

---

##  Quick Start (5 minutes)

### Option 1: SQLite (Default - No Setup Needed)
```bash
# Just run the app - SQLite will create predictions.db automatically
python run.py

# Select option 2: Run Streamlit app
```

 **Works immediately** - Perfect for development and testing

---

### Option 2: PostgreSQL (Local)
```bash
# 1. Run setup wizard
python scripts/setup_database.py

# 2. Select option 2 (PostgreSQL Local)
# 3. Enter credentials and connection details
# 4. File saves to .env

# 5. Initialize database
python scripts/setup_postgresql.py

# 6. Run the app
python run.py
```

 **Production-ready** - Recommended for real systems

---

### Option 3: Supabase (Cloud PostgreSQL)
```bash
# 1. Create account: https://supabase.com
# 2. Get connection string from Supabase dashboard
# 3. Run setup wizard
python scripts/setup_database.py

# 4. Select option 3 (Supabase)
# 5. Paste connection string
# 6. Run the app
python run.py
```

**Cloud-hosted** - No local PostgreSQL installation needed

---

## Before PostgreSQL Setup: What You Need

Before running the setup wizard, check that PostgreSQL is installed and running:

**Step 1: Check if PostgreSQL is Installed**
```bash
# Windows
psql --version

# Mac/Linux
which psql
```

If it says "command not found", download from: https://www.postgresql.org/download/

**Step 2: Check if PostgreSQL is Running**
```bash
# Windows: Open "Services" app → Look for "postgresql"
# Mac: pg_isready
# Linux: sudo systemctl status postgresql
```

**Step 3: Get Your Admin Password**
- During PostgreSQL installation, you set a password for the `postgres` user
- You'll need this to create the `hdp_user` in later steps

---

## Understanding PostgreSQL Configuration

When you choose **Option 2: PostgreSQL (Local)**, the setup wizard will ask you 5 questions:

### Step-by-Step PostgreSQL Setup Explained

#### Question 1: Host
```
Host [localhost]: _____
```
**What it asks**: Where is PostgreSQL located?  
**Default answer**: `localhost` (your own computer)  
**Other options**:
- `localhost` = Your own computer  (Choose this unless you have remote database)
- `192.168.1.100` = Another computer on your network
- `remote.example.com` = Cloud server

**Leave as default**: Just press ENTER

---

#### Question 2: Port
```
Port [5432]: _____
```
**What it asks**: Which port to connect on?  
**Default answer**: `5432` (PostgreSQL standard)  
**Meaning**: Like picking the right door to enter the database  
**Leave as default**: Just press ENTER (99% of the time this is correct)

---

#### Question 3: Username
```
Username [hdp_user]: _____
```
**What it asks**: Who are you? (database user login)  
**Default answer**: `hdp_user`  (Recommended for this project)  
**Examples**:
- `hdp_user` = Heart Disease Prediction user (recommended)
- `postgres` = Admin user (don't use this)
- `app_user` = Any custom name

**What to do**:
- **If first time**: Press ENTER to use `hdp_user`
- **If you created different user**: Type your username

---

#### Question 4: Password
```
Password [hdp_pass]: _____
```
**What it asks**: Secret password for the user  
**Default answer**: `hdp_pass` (For development only!)  
** IMPORTANT**:
- **Development**: `hdp_pass` is fine
- **Production**: Use a STRONG password like: `MyStr0ng!P@ss2026`

**What to do**:
- **Just learning**: Press ENTER
- **Production system**: Type a strong password

---

#### Question 5: Database
```
Database [hdp]: _____
```
**What it asks**: What is the database name?  
**Default answer**: `hdp` (Heart Disease Prediction)  
**Meaning**: The container that holds your data  
**Leave as default**: Just press ENTER

---

### Visual Summary of PostgreSQL Configuration

```
What it's building:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
postgresql://   hdp_user  :  hdp_pass  @  localhost  :  5432   /  hdp
                ↑           ↑            ↑            ↑        ↑
              User       Password      Host        Port    Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Final Connection String in .env:
DATABASE_URL=postgresql://hdp_user:hdp_pass@localhost:5432/hdp
```

---

### Common PostgreSQL Setup Scenarios

#### Scenario 1: First Time User (No PostgreSQL Installed Yet)
```
1. Install PostgreSQL from postgresql.org
2. During installation, remember the admin password
3. Run: python scripts/setup_database.py
4. When asked for credentials:
   Host: localhost (press ENTER)
   Port: 5432 (press ENTER)
   Username: hdp_user (press ENTER)
   Password: hdp_pass (press ENTER)
   Database: hdp (press ENTER)

THEN create the user first:
   psql -U postgres
   CREATE DATABASE hdp;
   CREATE USER hdp_user WITH PASSWORD 'hdp_pass';
   GRANT ALL PRIVILEGES ON DATABASE hdp TO hdp_user;
```

#### Scenario 2: PostgreSQL Already Installed
```
1. Open PostgreSQL pgAdmin or terminal
2. Create database: hdp
3. Run: python scripts/setup_database.py
4. Enter your existing credentials
5. Done!
```

#### Scenario 3: Using Different Username/Password
```
If you created PostgreSQL user like: my_app_user / MyPassword123

Run: python scripts/setup_database.py
When asked:
Host: localhost (ENTER)
Port: 5432 (ENTER)
Username: my_app_user (type it)
Password: MyPassword123 (type it)
Database: hdp (ENTER)
```

---

## PostgreSQL: Local vs Supabase Comparison

Not sure which to choose? Here's a quick comparison:

| Factor | PostgreSQL Local | Supabase (Cloud) |
|--------|------------------|------------------|
| **Setup Time** | 10 minutes (install PostgreSQL) | 5 minutes (create Supabase account) |
| **Installation** | Must install PostgreSQL | No installation needed |
| **Cost** | Free (local) | Free tier available, paid for scaling |
| **Best For** | Development, learning | Production, sharing online |
| **Backup Complexity** | Manual backup scripts | Automatic backups included |
| **Scaling** | Limited to your computer | Unlimited scaling |
| **Access** | Local only | Anywhere with internet |
| **Security** | Less secure (local) | Enterprise-grade security |
| **Performance** | Limited by your computer | Fast cloud servers |

### Quick Decision Guide:
- **Just learning?** → SQLite (no setup at all)
- **Development & testing?** → PostgreSQL Local (most control)
- **Deploying online?** → Supabase (auto-backup, secure, easy)
- **Team working together?** → Supabase (everyone can access)

---

## 🔧 Detailed Configuration

### Environment Variables (.env)

Create `.env` file from `.env.example`:
```bash
cp .env.example .env
```

**Edit `.env` with your chosen database**:

#### SQLite (Local Testing)
```env
DATABASE_URL=sqlite:///./predictions.db
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_ECHO=false
```

#### PostgreSQL (Local) - Explained
```env
DATABASE_URL=postgresql://hdp_user:your_password@localhost:5432/hdp
```

Breaking down the connection string:
```
postgresql://     hdp_user   :   your_password   @   localhost   :   5432   /   hdp
   ↓                ↓            ↓                   ↓             ↓        ↓
 Protocol       Username     Password             Host           Port   Database
```

**What each part means:**
- `postgresql://` = Protocol (type of database)
- `hdp_user` = Username to login
- `your_password` = Password for that user
- `localhost` = Computer where database lives (your own computer)
- `5432` = Port number (PostgreSQL standard)
- `hdp` = Database name

**Example with real values:**
```env
DATABASE_URL=postgresql://hdp_user:MyPassword123@localhost:5432/hdp
```

**Full .env file for PostgreSQL:**
```env
DATABASE_URL=postgresql://hdp_user:your_password@localhost:5432/hdp
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20
DATABASE_POOL_TIMEOUT=30
DATABASE_ECHO=false
```

#### PostgreSQL (Supabase Cloud)
```env
DATABASE_URL=postgresql://postgres.[project-id]:password@db.[project-id].supabase.co:5432/postgres
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_ECHO=false
```

---

## Setup Scripts

### 1. setup_database.py (Configuration Wizard)
**Purpose**: Create `.env` file interactively

```bash
python scripts/setup_database.py
```

**What it does**:
- Loads `.env.example` as template
- Prompts for database type (SQLite/PostgreSQL/Supabase)
- Validates connection details
- Saves configured `.env` file

**Output**: `.env` file ready to use

---

### 2. setup_postgresql.py (PostgreSQL Initialization)
**Purpose**: Create tables and verify connection

```bash
python scripts/setup_postgresql.py
```

**What it does**:
1. Tests database connection
2. Creates 4 normalized tables:
   - `model_artifacts` - Trained models
   - `model_metrics` - Performance metrics
   - `patient_inputs` - Patient data
   - `predictions` - Prediction results
3. Verifies table creation
4. Displays schema summary

**Prerequisites**: 
- PostgreSQL installed locally (or using Supabase)
- `.env` configured with valid connection

---

## Database Schema

### Tables Created

#### 1. model_artifacts
```sql
version BIGSERIAL PRIMARY KEY,
preprocessor_path TEXT,
model_path TEXT,
model_type VARCHAR(50),
trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

**Purpose**: Store trained model files and metadata  
**Key Field**: `version` (identifies model version)

---

#### 2. model_metrics
```sql
id BIGSERIAL PRIMARY KEY,
version BIGINT (Foreign Key),
auc DOUBLE PRECISION,
accuracy DOUBLE PRECISION,
f1_score DOUBLE PRECISION,
test_auc DOUBLE PRECISION,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

**Purpose**: Store model performance metrics  
**Key Field**: `version` (links to model_artifacts)

---

#### 3. patient_inputs
```sql
id BIGSERIAL PRIMARY KEY,
age INTEGER,
sex INTEGER,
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
```

**Purpose**: Store patient clinical data (13 features)  
**Key Field**: `id` (patient record ID)

---

#### 4. predictions
```sql
id BIGSERIAL PRIMARY KEY,
patient_input_id BIGINT (Foreign Key),
model_version BIGINT (Foreign Key),
probability DOUBLE PRECISION,
risk_band VARCHAR(20),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

**Purpose**: Store prediction results  
**Key Fields**: 
- `patient_input_id` → links to patient_inputs
- `model_version` → links to model_artifacts

---

## Verification

### Test Connection
```bash
# Using the launcher
python run.py
# Select option 3: Test database connection

# Or directly
python scripts/setup_postgresql.py
```

**Expected Output**:
```
 Connection successful!
 Predictions table ready
 DATABASE IS READY TO USE!
```

---

### Verify Tables Exist
```bash
# SQLite
sqlite3 predictions.db ".tables"
# Should show: model_artifacts model_metrics patient_inputs predictions

# PostgreSQL
psql -d hdp -U hdp_user -c "\dt"
# Should show: 4 tables
```

---

##  Troubleshooting

### Error: "insufficient privilege for schema public"
**Cause**: User doesn't have schema permissions  
**Fix**: Grant permissions as superuser
```sql
GRANT USAGE ON SCHEMA public TO hdp_user;
GRANT CREATE ON SCHEMA public TO hdp_user;
```

---

### Error: "Could not connect to database"
**Causes**:
1. PostgreSQL not running
2. Wrong credentials in `.env`
3. Database doesn't exist

**Fix**:
```bash
# 1. Check if PostgreSQL is running
pg_isready -h localhost

# 2. Verify connection string format
# postgresql://username:password@host:port/database

# 3. Create database if missing
createdb -U postgres hdp
```

---

### Error: "Table already exists"
**Cause**: Tables already created in previous run  
**Fix**: This is OK! The script checks if tables exist first:
```bash
python scripts/setup_postgresql.py  # Safe to run multiple times
```

---

### Error: ".env file not found"
**Cause**: `.env` not created yet  
**Fix**: Run setup wizard
```bash
python scripts/setup_database.py
```

---

## Security Best Practices

### Never Commit .env
```bash
# Remove from tracking if accidentally committed
git rm --cached .env
git commit -m "Remove .env from tracking"
```

### Use Strong Passwords
```
GOOD:  MyStr0ng!P@ssw0rd#2026
BAD:   password123
```

### Change Default Credentials
Don't use `hdp_user:hdp_pass` in production!
```bash
# Create new user in PostgreSQL
CREATE USER production_user WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON hdp TO production_user;
```

### Rotate Credentials Regularly
- Every 3 months in production
- Every 6 months in development

---

## Connection Pool Settings

Default values (can be overridden in `.env`):

```env
DATABASE_POOL_SIZE=5           # Min connections to keep open
DATABASE_MAX_OVERFLOW=10       # Max extra connections allowed
DATABASE_POOL_TIMEOUT=30       # Seconds to wait for connection
DATABASE_ECHO=false            # Log SQL queries (development only)
```

### Tuning for Your Environment

**Development (Few users)**:
```env
DATABASE_POOL_SIZE=2
DATABASE_MAX_OVERFLOW=5
```

**Production (Many concurrent users)**:
```env
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40
```

---

## Switching Databases

You can switch between SQLite, PostgreSQL, and Supabase anytime:

```bash
# 1. Edit .env
nano .env

# 2. Change DATABASE_URL to different database

# 3. Restart app
python run.py
```

**No code changes needed** - All handled automatically by SQLAlchemy!

---

## Database Schema SQL

To manually create tables in PostgreSQL:

```bash
psql -d hdp -U hdp_user -f sql/init_db.sql
```

The `sql/init_db.sql` file contains:
- All 4 table definitions
- Foreign key constraints
- Indexes for performance
- Role grants
- Default values

---

## Common Tasks

### Reset Database (Delete All Data)
```bash
# SQLite
rm predictions.db
# Next run will recreate empty database

# PostgreSQL
python scripts/reset_postgresql_db.py  # Careful: drops entire DB!
```

### Backup Database
```bash
# SQLite
cp predictions.db predictions.db.backup

# PostgreSQL
pg_dump -U hdp_user -d hdp > backup.sql
```

### Restore from Backup
```bash
# PostgreSQL
psql -U hdp_user -d hdp < backup.sql
```

---

## Tips & Best Practices

### Tip 1: Use SQLite for Development
- No installation needed
- No credentials to manage
- Single file to backup

### Tip 2: Use PostgreSQL for Production
-  Better performance at scale
-  Better security
-  Better for multiple users

### Tip 3: Use Supabase for Quick Deployment
-  Cloud-hosted (no server setup)
-  Built-in backups
-  Easy scaling

### Tip 4: Test Before Production
```bash
# Always test on PostgreSQL locally first
# Then move connection string to Supabase when ready
```

---


## FAQ

**Q: Can I use MySQL instead?**  
A: Not officially tested. You'd need to modify SQLAlchemy configuration in `src/hdp/config.py`

**Q: How do I import existing data?**  
A: Use `INSERT` statements in SQL, or write a Python migration script


**Q: Can multiple instances use same database?**  
A: Yes, PostgreSQL supports concurrent connections. SQLite is single-writer only.

**Q: How do I monitor database size?**  
A: PostgreSQL: `SELECT pg_database_size('hdp');` | SQLite: `ls -lh predictions.db`

---

## Still Having Issues?

1. Check logs: `tail -f training_log.txt`
2. Test connection: `python run.py` → Select option 3
3. Verify .env: `cat .env | grep DATABASE_URL`
4. Check database exists: `psql -l` (PostgreSQL) or `ls predictions.db` (SQLite)

---

**Last Updated**: March 2, 2026  
**Supported**: SQLite, PostgreSQL, Supabase
