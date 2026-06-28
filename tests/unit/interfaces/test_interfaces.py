"""
Simple test to verify that interface modules can be imported
"""

import sys
import os

def test_api_import():
    """Test that API module can be imported."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'interfaces', 'api'))
        import main
        print("✓ API module imported successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to import API module: {e}")
        return False

def test_cli_import():
    """Test that CLI module can be imported."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'interfaces', 'cli'))
        import main
        print("✓ CLI module imported successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to import CLI module: {e}")
        return False

def test_erp_import():
    """Test that ERP module can be imported."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'interfaces', 'erp'))
        from sap.connector import SAPConnector
        from erp.base import BaseERPConnector
        print("✓ ERP module imported successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to import ERP module: {e}")
        return False

def test_file_io_import():
    """Test that file I/O module can be imported."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'interfaces', 'file_io'))
        from csv.handler import CSVFileHandler
        from file_io.base import BaseFileHandler
        print("✓ File I/O module imported successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to import file I/O module: {e}")
        return False

def main():
    """Run all import tests."""
    print("Testing Interface Module Imports")
    print("=" * 40)

    results = []
    results.append(test_api_import())
    results.append(test_cli_import())
    results.append(test_erp_import())
    results.append(test_file_io_import())

    passed = sum(results)
    total = len(results)

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All interface modules imported successfully!")
        return 0
    else:
        print("❌ Some interface modules failed to import")
        return 1

if __name__ == '__main__':
    sys.exit(main())