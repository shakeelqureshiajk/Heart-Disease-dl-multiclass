#!/usr/bin/env python3
"""
One-command setup script for Heart Disease Prediction project.
Works on Windows, Linux, and macOS.
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print('='*60)
    try:
        subprocess.run(cmd, shell=True, check=True)
        print(f"✓ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} - FAILED")
        return False

def main():
    print("\n" + "="*60)
    print("  HEART DISEASE PREDICTION - AUTOMATED SETUP")
    print("="*60)
    
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Step 1: Check Python version
    if sys.version_info < (3, 11):
        print("\n✗ ERROR: Python 3.11+ required")
        print(f"  Current version: {sys.version}")
        sys.exit(1)
    print(f"✓ Python version: {sys.version.split()[0]}")
    
    # Step 2: Create virtual environment
    venv_path = project_root / ".venv"
    if not venv_path.exists():
        if not run_command(f"{sys.executable} -m venv .venv", "Creating virtual environment"):
            sys.exit(1)
    else:
        print("\n✓ Virtual environment already exists")
    
    # Step 3: Determine pip path
    if sys.platform == "win32":
        pip_cmd = str(venv_path / "Scripts" / "pip.exe")
        python_cmd = str(venv_path / "Scripts" / "python.exe")
    else:
        pip_cmd = str(venv_path / "bin" / "pip")
        python_cmd = str(venv_path / "bin" / "python")
    
    # Step 4: Upgrade pip
    if not run_command(f'"{pip_cmd}" install --upgrade pip', "Upgrading pip"):
        sys.exit(1)
    
    # Step 5: Install requirements
    if not run_command(f'"{pip_cmd}" install -r requirements.txt', "Installing dependencies"):
        sys.exit(1)
    
    # Step 6: Success message
    print("\n" + "="*60)
    print("  ✓ SETUP COMPLETE!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Activate virtual environment:")
    if sys.platform == "win32":
        print("     .venv\\Scripts\\Activate.ps1    (PowerShell)")
        print("     .venv\\Scripts\\activate.bat    (CMD)")
    else:
        print("     source .venv/bin/activate")
    print("\n  2. Run the launcher:")
    print("     python run.py")
    print("\n  3. Or run Streamlit directly:")
    print("     streamlit run app/streamlit_app.py")
    print()

if __name__ == "__main__":
    main()