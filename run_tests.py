#!/usr/bin/env python3
"""
Test runner script for LeetCode Scraper
Provides convenient commands for running different types of tests
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    print("=" * 50)
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False

def install_test_dependencies():
    """Install test dependencies"""
    return run_command(
        "pip install pytest pytest-mock pytest-cov",
        "Installing test dependencies"
    )

def run_all_tests():
    """Run all tests"""
    return run_command(
        "python -m pytest tests/ -v",
        "Running all tests"
    )

def run_unit_tests():
    """Run only unit tests"""
    return run_command(
        "python -m pytest tests/ -v -m 'not integration'",
        "Running unit tests only"
    )

def run_integration_tests():
    """Run only integration tests"""
    return run_command(
        "python -m pytest tests/test_integration.py -v",
        "Running integration tests only"
    )

def run_tests_with_coverage():
    """Run tests with coverage report"""
    return run_command(
        "python -m pytest tests/ --cov=. --cov-report=html --cov-report=term",
        "Running tests with coverage analysis"
    )

def run_specific_test_file(test_file):
    """Run a specific test file"""
    return run_command(
        f"python -m pytest tests/{test_file} -v",
        f"Running tests from {test_file}"
    )

def run_quick_smoke_test():
    """Run a quick smoke test of core functionality"""
    return run_command(
        "python -m pytest tests/test_config.py::TestConfigConstants::test_base_url_format tests/test_utils.py::TestCleanText::test_clean_basic_text -v",
        "Running quick smoke test"
    )

def main():
    """Main test runner interface"""
    if len(sys.argv) < 2:
        print("🧪 LEETCODE SCRAPER TEST RUNNER")
        print("=" * 40)
        print("Usage: python run_tests.py <command>")
        print()
        print("Available commands:")
        print("  install     - Install test dependencies")
        print("  all         - Run all tests")
        print("  unit        - Run unit tests only")
        print("  integration - Run integration tests only")
        print("  coverage    - Run tests with coverage report")
        print("  smoke       - Run quick smoke test")
        print("  config      - Run config tests only")
        print("  utils       - Run utils tests only")
        print("  scraper     - Run scraper tests only")
        print("  filters     - Run filter tests only")
        print()
        print("Examples:")
        print("  python run_tests.py all")
        print("  python run_tests.py unit")
        print("  python run_tests.py coverage")
        return
    
    command = sys.argv[1].lower()
    
    # Check if we're in the right directory
    if not Path("tests").exists():
        print("❌ Error: tests directory not found. Run this script from the project root.")
        return
    
    success = False
    
    if command == "install":
        success = install_test_dependencies()
    elif command == "all":
        success = run_all_tests()
    elif command == "unit":
        success = run_unit_tests()
    elif command == "integration":
        success = run_integration_tests()
    elif command == "coverage":
        success = run_tests_with_coverage()
    elif command == "smoke":
        success = run_quick_smoke_test()
    elif command == "config":
        success = run_specific_test_file("test_config.py")
    elif command == "utils":
        success = run_specific_test_file("test_utils.py")
    elif command == "scraper":
        success = run_specific_test_file("test_scraper.py")
    elif command == "filters":
        success = run_specific_test_file("test_filters.py")
    else:
        print(f"❌ Unknown command: {command}")
        print("Run 'python run_tests.py' for help")
        return
    
    if success:
        print("\n✅ Tests completed successfully!")
    else:
        print("\n❌ Tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()