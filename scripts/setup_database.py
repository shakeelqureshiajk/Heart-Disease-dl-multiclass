#!/usr/bin/env python3
"""Interactive database setup wizard - Copy .env.example to .env and configure it."""

import os
import sys
from pathlib import Path

# Colors for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header():
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}")
    print("DATABASE SETUP WIZARD")
    print("Configure your database connection (PostgreSQL, SQLite, Supabase)")
    print(f"{'='*60}{Colors.END}\n")

def print_success(msg):
    print(f"{Colors.GREEN}[SUCCESS] {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}[INFO] {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}[WARNING] {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}[ERROR] {msg}{Colors.END}")

def get_project_root():
    """Find project root directory."""
    current = Path(__file__).resolve().parent
    while current != current.parent:
        if (current / "requirements.txt").exists() or (current / "src" / "hdp").exists():
            return current
        current = current.parent
    return Path(__file__).resolve().parents[1]

def env_exists():
    """Check if .env file already exists."""
    env_file = get_project_root() / ".env"
    return env_file.exists()

def load_env_example():
    """Load .env.example as template."""
    env_example = get_project_root() / ".env.example"
    if not env_example.exists():
        print_error(f".env.example not found at {env_example}")
        return None
    
    with open(env_example) as f:
        return f.read()

def save_env_file(content):
    """Save .env file."""
    env_file = get_project_root() / ".env"
    
    try:
        with open(env_file, 'w') as f:
            f.write(content)
        print_success(f".env file created at {env_file}")
        return True
    except Exception as e:
        print_error(f"Failed to save .env: {e}")
        return False

def setup_sqlite():
    """Setup local SQLite database."""
    print(f"\n{Colors.BOLD}Option 1: SQLite (Local Testing){Colors.END}")
    print("• No setup required")
    print("• File-based database: ./predictions.db")
    print("• Perfect for development and testing")
    
    # Create clean SQLite configuration (don't parse .env.example)
    env_content = """# Heart Disease Prediction using Deep Learning with Multi-Class Classification
# Database Configuration
# Uncomment ONE of the options below

# SQLite (Local File-based Database) - ACTIVE
DATABASE_URL=sqlite:///./predictions.db

# PostgreSQL (Local Installation) - Uncomment to use
# DATABASE_URL=postgresql://hdp_user:hdp_pass@localhost:5432/hdp

# Supabase (Cloud PostgreSQL) - Uncomment to use
# DATABASE_URL=postgresql://postgres.projectid:password@db.projectid.supabase.co:5432/postgres

# Connection Pool Settings
DATABASE_POOL_SIZE=2
DATABASE_MAX_OVERFLOW=5
DATABASE_POOL_TIMEOUT=30
DATABASE_ECHO=false
"""
    return env_content

def setup_postgresql_local():
    """Setup local PostgreSQL database."""
    print(f"\n{Colors.BOLD}Option 2: PostgreSQL (Local){Colors.END}")
    print("Requires: PostgreSQL installed and running")
    
    print("\nConnection details:")
    host = input("  Host [localhost]: ").strip() or "localhost"
    port = input("  Port [5432]: ").strip() or "5432"
    user = input("  Username [hdp_user]: ").strip() or "hdp_user"
    password = input("  Password [hdp_pass]: ").strip() or "hdp_pass"
    database = input("  Database [hdp]: ").strip() or "hdp"
    
    db_url = f"postgresql://{user}:{password}@{host}:{port}/{database}"
    print_info(f"Connection string: {user}@{host}:{port}/{database}")
    
    # Create clean PostgreSQL configuration (don't parse .env.example)
    env_content = f"""# Heart Disease Prediction using Deep Learning with Multi-Class Classification
# Database Configuration
# Uncomment ONE of the options below

# SQLite (Local File-based Database) - Uncomment to use
# DATABASE_URL=sqlite:///./predictions.db

# PostgreSQL (Local Installation) - ACTIVE
DATABASE_URL={db_url}

# Supabase (Cloud PostgreSQL) - Uncomment to use
# DATABASE_URL=postgresql://postgres.projectid:password@db.projectid.supabase.co:5432/postgres

# Connection Pool Settings
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20
DATABASE_POOL_TIMEOUT=30
DATABASE_ECHO=false
"""
    return env_content

def setup_supabase():
    """Setup Supabase (PostgreSQL cloud)."""
    print(f"\n{Colors.BOLD}Option 3: Supabase (PostgreSQL Cloud){Colors.END}")
    print("• Cloud-hosted PostgreSQL database")
    print("• Requires Supabase account")
    print("• Get connection string from Supabase dashboard")
    
    print("\nSteps:")
    print("1. Go to https://supabase.com/dashboard")
    print("2. Click 'Connect' on your project")
    print("3. Select 'Python' to get connection string")
    print("4. Paste the connection string below")
    
    connection_string = input("\nEnter Supabase connection string: ").strip()
    
    if not connection_string.startswith('postgresql://'):
        print_error("Invalid connection string format")
        return None
    
    # Create clean Supabase configuration (don't parse .env.example)
    env_content = f"""# Heart Disease Prediction using Deep Learning with Multi-Class Classification
# Database Configuration
# Uncomment ONE of the options below

# SQLite (Local File-based Database) - Uncomment to use
# DATABASE_URL=sqlite:///./predictions.db

# PostgreSQL (Local Installation) - Uncomment to use
# DATABASE_URL=postgresql://hdp_user:hdp_pass@localhost:5432/hdp

# Supabase (Cloud PostgreSQL) - ACTIVE
DATABASE_URL={connection_string}

# Connection Pool Settings
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_ECHO=false
"""
    return env_content

def verify_setup(env_content):
    """Verify the setup and provide next steps."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}")
    print("VERIFICATION")
    print(f"{'='*60}{Colors.END}\n")
    
    # Check for DATABASE_URL
    if 'DATABASE_URL=' not in env_content:
        print_error("DATABASE_URL not found in configuration")
        return False
    
    # Extract database type
    for line in env_content.split('\n'):
        if line.startswith('DATABASE_URL='):
            url = line.split('=', 1)[1]
            if 'sqlite' in url:
                print_success("SQLite database configured")
                print_info("Database file: ./predictions.db")
            elif 'supabase' in url:
                print_success("Supabase (PostgreSQL) database configured")
                # Show masked connection string
                masked = url.split('@')[0] + '@***'
                print_info(f"Connection: {masked}")
            elif 'postgresql' in url:
                print_success("PostgreSQL database configured")
                # Show masked connection string
                masked = url.split('@')[0] + '@***'
                print_info(f"Connection: {masked}")
            break
    
    print(f"\n{Colors.BOLD}Next steps:{Colors.END}")
    print("1. Run: python test_db_connection.py (to verify connection)")
    print("2. Run: python -m streamlit run app/streamlit_app.py (to start app)")
    print("\nTo change database later:")
    print("• Edit .env file and change DATABASE_URL")
    print("• No code changes needed!")
    
    return True

def main():
    print_header()
    
    # Check if .env already exists
    if env_exists():
        print_warning(".env file already exists!")
        choice = input("Overwrite existing .env? (y/n) [n]: ").strip().lower() or "n"
        if choice != "y":
            print_info("Setup cancelled. Keep existing .env")
            return
    
    # Show menu
    print(f"{Colors.BOLD}Select database type:{Colors.END}")
    print("1) SQLite (Local - No setup needed)")
    print("2) PostgreSQL (Local - Requires local PostgreSQL)")
    print("3) Supabase (Cloud - Easiest for production)")
    print("4) Exit without changes")
    
    choice = input("\nChoice [1]: ").strip() or "1"
    
    env_content = None
    
    if choice == "1":
        env_content = setup_sqlite()
    elif choice == "2":
        env_content = setup_postgresql_local()
    elif choice == "3":
        env_content = setup_supabase()
    elif choice == "4":
        print_info("Setup cancelled")
        return
    else:
        print_error("Invalid choice")
        return
    
    if env_content is None:
        print_error("Setup failed")
        return
    
    # Save the configuration
    if save_env_file(env_content):
        verify_setup(env_content)
        print(f"\n{Colors.GREEN}{Colors.BOLD}Setup complete!{Colors.END}\n")
    else:
        print_error("Failed to save configuration")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_info("\nSetup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
