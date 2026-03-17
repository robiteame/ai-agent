#!/usr/bin/env python
"""
Script to run Playwright tests for MCP clients
"""

import subprocess
import sys
import os

def run_tests():
    """Run the Playwright tests"""
    # Change to the tests directory
    tests_dir = os.path.join(os.path.dirname(__file__), 'tests')

    print("Running Playwright tests for MCP clients...")
    print(f"Tests directory: {tests_dir}")

    # Run the tests using pytest
    result = subprocess.run([
        sys.executable, '-m', 'pytest',
        tests_dir,
        '-v',  # Verbose output
        '--tb=short'  # Short traceback
    ], cwd=os.path.dirname(tests_dir))

    return result.returncode

if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)