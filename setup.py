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
    if sys.version_info < (3, 11) or sys.version_info >= (3, 13):
        print("\n✗ ERROR: Python 3.11.x to 3.12.x required")
        print(f"  Current version: {sys.version}")
        print("  Recommended: use Python 3.11 for best compatibility")
        sys.exit(1)
    print(f"✓ Python version: {sys.version.split()[0]}")
    
    # Step 2: Create virtual environment
    venv_path = project_root / ".venv"
    if not venv_path.exists():
        if not run_command(f"{sys.executable} -m venv .venv", "Creating virtual environment"):
            sys.exit(1)
    else:
        print("\n✓ Virtual environment already exists")

    # Validate the venv interpreter to avoid silent mismatches.
    if sys.platform == "win32":
        venv_python = venv_path / "Scripts" / "python.exe"
    else:
        venv_python = venv_path / "bin" / "python"

    if not venv_python.exists():
        print("\n✗ ERROR: Existing .venv is incomplete (python executable not found)")
        print("  Delete .venv and run setup again")
        sys.exit(1)

    try:
        venv_version_raw = subprocess.check_output(
            [str(venv_python), "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
            text=True,
        ).strip()
        venv_major, venv_minor = map(int, venv_version_raw.split("."))
    except Exception:
        print("\n✗ ERROR: Could not detect Python version from existing .venv")
        print("  Delete .venv and run setup again")
        sys.exit(1)

    if (venv_major, venv_minor) < (3, 11) or (venv_major, venv_minor) >= (3, 13):
        print(f"\n✗ ERROR: Existing .venv uses unsupported Python {venv_major}.{venv_minor}")
        print("  Supported versions: 3.11.x to 3.12.x")
        print("  Delete .venv and rerun using Python 3.11")
        sys.exit(1)

    current_major, current_minor = sys.version_info[:2]
    if (venv_major, venv_minor) != (current_major, current_minor):
        print(
            f"\n✗ ERROR: Existing .venv uses Python {venv_major}.{venv_minor} "
            f"but setup is running with Python {current_major}.{current_minor}"
        )
        print("  Delete .venv and rerun, e.g.: py -3.11 setup.py")
        sys.exit(1)
    print(f"✓ .venv Python version: {venv_major}.{venv_minor}")
    
    # Step 3: Determine pip path
    if sys.platform == "win32":
        python_cmd = str(venv_path / "Scripts" / "python.exe")
    else:
        python_cmd = str(venv_path / "bin" / "python")
    
    # Step 4: Upgrade pip
    if not run_command(f'"{python_cmd}" -m pip install --upgrade pip', "Upgrading pip"):
        sys.exit(1)
    
    # Step 5: Install requirements
    if not run_command(f'"{python_cmd}" -m pip install -r requirements.txt', "Installing dependencies"):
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