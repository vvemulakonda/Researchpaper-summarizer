#!/usr/bin/env python3
"""
Test script for AI Research Assistant
"""

import os
import sys
import importlib
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing module imports...")
    
    modules = [
        'flask',
        'flask_cors',
        'openai',
        'fitz',  # PyMuPDF
        'faiss',
        'numpy',
        'pandas',
        'tiktoken'
    ]
    
    failed_imports = []
    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✓ {module}")
        except ImportError as e:
            print(f"✗ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\nFailed to import: {', '.join(failed_imports)}")
        return False
    else:
        print("✓ All modules imported successfully")
        return True

def test_directories():
    """Test if required directories exist"""
    print("\nTesting directory structure...")
    
    directories = [
        'backend',
        'frontend',
        'ml',
        'data',
        'docs'
    ]
    
    missing_dirs = []
    for directory in directories:
        if os.path.exists(directory):
            print(f"✓ {directory}/")
        else:
            print(f"✗ {directory}/ (missing)")
            missing_dirs.append(directory)
    
    if missing_dirs:
        print(f"\nMissing directories: {', '.join(missing_dirs)}")
        return False
    else:
        print("✓ All directories exist")
        return True

def test_files():
    """Test if required files exist"""
    print("\nTesting required files...")
    
    files = [
        'backend/app.py',
        'backend/routes.py',
        'backend/config.py',
        'ml/pdf_parser.py',
        'ml/embedding_generator.py',
        'ml/vector_search.py',
        'ml/rag_engine.py',
        'ml/citation_generator.py',
        'frontend/index.html',
        'frontend/style.css',
        'frontend/script.js',
        'requirements.txt',
        'README.md'
    ]
    
    missing_files = []
    for file in files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} (missing)")
            missing_files.append(file)
    
    if missing_files:
        print(f"\nMissing files: {', '.join(missing_files)}")
        return False
    else:
        print("✓ All files exist")
        return True

def test_api_keys():
    """Test if API keys are configured"""
    print("\nTesting API configuration...")
    
    # Check for OpenAI direct API
    openai_key = os.getenv('OPENAI_API_KEY')
    
    # Check for Azure OpenAI
    azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    azure_key = os.getenv('AZURE_OPENAI_API_KEY')
    
    if openai_key:
        print("✓ OpenAI API key is set")
        return True
    elif azure_endpoint and azure_key:
        print("✓ Azure OpenAI configuration is set")
        print(f"  Endpoint: {azure_endpoint}")
        return True
    else:
        print("✗ No API configuration found")
        print("   Set either:")
        print("   - OpenAI: export OPENAI_API_KEY='your-key-here'")
        print("   - Azure: export AZURE_OPENAI_ENDPOINT='your-endpoint'")
        print("   - Azure: export AZURE_OPENAI_API_KEY='your-key-here'")
        return False

def test_flask_app():
    """Test if Flask app can be created"""
    print("\nTesting Flask app creation...")
    
    try:
        # Temporarily add backend to path
        sys.path.insert(0, 'backend')
        from app import create_app
        
        app = create_app()
        print("✓ Flask app created successfully")
        return True
    except Exception as e:
        print(f"✗ Flask app creation failed: {e}")
        return False
    finally:
        # Clean up path
        if 'backend' in sys.path:
            sys.path.remove('backend')

def main():
    """Run all tests"""
    print("🧪 Testing AI Research Assistant Setup")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_directories,
        test_files,
        test_api_keys,
        test_flask_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All tests passed! Setup is complete.")
        print("\nTo run the application:")
        print("1. python backend/app.py")
        print("2. Open frontend/index.html in your browser")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nCommon solutions:")
        print("1. Run: pip install -r requirements.txt")
        print("2. Set API keys (see configuration section)")
        print("3. Check that all files are in the correct locations")

if __name__ == '__main__':
    main() 