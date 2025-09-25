#!/usr/bin/env python3
"""
Test runner for VilniusQuests bot tests.
"""
import subprocess
import sys
import os

def run_tests():
    """Run the test suite."""
    print("🧪 Running VilniusQuests Bot Tests")
    print("=" * 50)
    
    # Check if pytest is installed
    try:
        import pytest
        print(f"✅ pytest version: {pytest.__version__}")
    except ImportError:
        print("❌ pytest not installed. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pytest", "pytest-asyncio"])
    
    # Run tests
    cmd = [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]
    
    print(f"Running: {' '.join(cmd)}")
    print()
    
    result = subprocess.run(cmd, capture_output=False)
    
    if result.returncode == 0:
        print("\n✅ All tests passed!")
    else:
        print(f"\n❌ Tests failed with exit code: {result.returncode}")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
