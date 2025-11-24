#!/usr/bin/env python3
"""
Test runner script for OMR Grading Pro
"""

import subprocess
import sys
import os

def run_tests():
    """Run the test suite with coverage"""
    
    print("🚀 Running OMR Grading Pro Test Suite...")
    print("=" * 50)
    
    # Run tests with coverage
    result = subprocess.run([
        "pytest", 
        "tests/", 
        "-v", 
        "--cov=app",
        "--cov-report=term-missing",
        "--cov-report=html:coverage_report"
    ])
    
    print("=" * 50)
    
    if result.returncode == 0:
        print("✅ All tests passed!")
        
        # Show coverage summary
        subprocess.run(["coverage", "report"])
        
        print(f"\n📊 Detailed coverage report: file://{os.path.abspath('coverage_report/index.html')}")
    else:
        print("❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()