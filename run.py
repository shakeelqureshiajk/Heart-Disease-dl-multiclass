#!/usr/bin/env python3
"""
Main launcher script for Heart Disease Prediction project.
Provides easy access to common tasks.
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

# Colors for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header():
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}")
    print("HEART DISEASE PREDICTION USING DEEP LEARNING")
    print("WITH MULTI-CLASS CLASSIFICATION - PROJECT LAUNCHER")
    print(f"{'='*70}{Colors.END}\n")

def print_menu():
    print(f"{Colors.BOLD}Select an option:{Colors.END}\n")
    print(f"{Colors.GREEN}1){Colors.END} Train all models")
    print(f"{Colors.GREEN}2){Colors.END} Run Streamlit app")
    print(f"{Colors.GREEN}3){Colors.END} Setup database (.env configuration)")
    print(f"{Colors.GREEN}4){Colors.END} View database guide")
    print(f"{Colors.YELLOW}5){Colors.END} Exit")
    print()

def get_python_cmd():
    """Get the correct Python command for the environment."""
    venv_python = Path(".venv/Scripts/python.exe")
    if venv_python.exists():
        return str(venv_python)
    return sys.executable

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{Colors.BLUE}> {description}...{Colors.END}")
    try:
        result = subprocess.run(cmd, shell=True, check=True)
        print(f"{Colors.GREEN} {description} completed{Colors.END}")
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"{Colors.RED} {description} failed with error code {e.returncode}{Colors.END}")
        return False
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW} Cancelled by user{Colors.END}")
        return False

def train_models():
    """Train all models."""
    python_cmd = get_python_cmd()
    return run_command(
        f'"{python_cmd}" scripts/training/train_models.py',
        "Training all models"
    )

def run_streamlit():
    """Run the Streamlit app."""
    python_cmd = get_python_cmd()
    print(f"\n{Colors.BLUE}> Starting Streamlit app...{Colors.END}")
    print(f"{Colors.YELLOW}Press Ctrl+C to stop the server{Colors.END}\n")
    try:
        subprocess.run(f'"{python_cmd}" -m streamlit run app/streamlit_app.py', shell=True)
    except KeyboardInterrupt:
        print(f"\n{Colors.GREEN} Streamlit app stopped{Colors.END}")

def test_database():
    """Test database connection."""
    python_cmd = get_python_cmd()
    return run_command(
        f'"{python_cmd}" scripts/database_tests/test_database_module.py',
        "Testing database connection"
    )

def test_predictions():
    """Test database predictions."""
    python_cmd = get_python_cmd()
    return run_command(
        f'"{python_cmd}" scripts/database_tests/test_database_predictions.py',
        "Testing database predictions"
    )

def setup_database():
    """Run database setup wizard."""
    python_cmd = get_python_cmd()
    return run_command(
        f'"{python_cmd}" scripts/setup_database.py',
        "Database setup wizard"
    )

def view_guide():
    """View database guide."""
    guide_path = PROJECT_ROOT / "docs" / "DATABASE_SETUP.md"
    if guide_path.exists():
        print(f"\n{Colors.GREEN}Opening {guide_path}...{Colors.END}")
        if sys.platform == "win32":
            subprocess.run(f'start "" "{guide_path}"', shell=True)
        elif sys.platform == "darwin":
            subprocess.run(['open', str(guide_path)])
        else:
            subprocess.run(['xdg-open', str(guide_path)])
    else:
        print(f"{Colors.RED} {guide_path} not found{Colors.END}")

def run_all_tests():
    """Run all test scripts."""
    print(f"\n{Colors.BOLD}Running all tests...{Colors.END}")
    
    tests = [
        ("Database connection test", test_database),
        ("Database predictions test", test_predictions),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n{Colors.BLUE}{'─'*70}{Colors.END}")
        success = test_func()
        results.append((name, success))
    
    # Summary
    print(f"\n{Colors.BOLD}{'='*70}")
    print("TEST SUMMARY")
    print(f"{'='*70}{Colors.END}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = f"{Colors.GREEN}[PASS]{Colors.END}" if success else f"{Colors.RED}[FAIL]{Colors.END}"
        print(f"{status} - {name}")
    
    print(f"\n{Colors.BOLD}Total: {passed}/{total} passed{Colors.END}\n")

def main():
    """Main launcher loop."""
    print_header()
    
    while True:
        print_menu()
        choice = input(f"{Colors.BOLD}Enter your choice (1-5): {Colors.END}").strip()
        
        if choice == "1":
            train_models()
        elif choice == "2":
            run_streamlit()
        elif choice == "3":
            setup_database()
        elif choice == "4":
            view_guide()
        elif choice == "5":
            print(f"\n{Colors.GREEN}Goodbye!{Colors.END}\n")
            break
        else:
            print(f"\n{Colors.RED} Invalid choice. Please enter 1-5.{Colors.END}\n")
        
        if choice in ["1", "3"]:
            input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.END}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Cancelled by user. Goodbye!{Colors.END}\n")
        sys.exit(0)


