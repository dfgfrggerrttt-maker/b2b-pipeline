#!/usr/bin/env python3
"""Complete B2B Pipeline Project Setup - Runs all 5 parts"""

import os
import sys
import subprocess
from pathlib import Path


PROJECT_NAME = "autonomous-b2b-pipeline"


def run_script(script_name):
    print(f"\n{'=' * 70}")
    print(f"Running {script_name}")
    print('=' * 70)
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            check=True,
            capture_output=False
        )
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"\nError running {script_name}: {e}")
        return False
    except FileNotFoundError:
        print(f"\nScript not found: {script_name}")
        return False


def main():
    print("=" * 70)
    print("B2B Pipeline Project - Complete Setup")
    print("=" * 70)
    print()
    
    project_dir = Path(PROJECT_NAME)
    if not project_dir.exists():
        print(f"Creating project directory: {PROJECT_NAME}")
        project_dir.mkdir()
    
    os.chdir(project_dir)
    
    scripts = [
        "setup_part1.py",
        "setup_part2.py",
        "setup_part3.py",
        "setup_part4.py",
        "setup_part5.py"
    ]
    
    for script in scripts:
        if not run_script(script):
            print(f"\nFailed at {script}")
            return 1
    
    print()
    print("=" * 70)
    print("COMPLETE SETUP FINISHED!")
    print("=" * 70)
    print()
    print("Your B2B Pipeline project is ready!")
    print()
    print("Location: " + str(Path.cwd()))
    print()
    print("Next steps:")
    print("   1. cd " + PROJECT_NAME)
    print("   2. python -m venv venv")
    print("   3. source venv/bin/activate")
    print("   4. pip install -r requirements.txt")
    print("   5. cp .env.example .env")
    print("   6. alembic upgrade head")
    print("   7. python scripts/seed.py")
    print("   8. uvicorn app.main:app --reload")
    print()
    print("Access:")
    print("   - API: http://localhost:8000")
    print("   - Docs: http://localhost:8000/docs")
    print()
    print("Default credentials:")
    print("   Email: admin@b2b-pipeline.com")
    print("   Password: Admin@123!")
    print()
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
