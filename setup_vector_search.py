#!/usr/bin/env python3
"""
Setup script for VectorSearch functionality
"""

import os
import sys
import subprocess
import importlib
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} is not supported")
        print("Please use Python 3.8 or higher")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    return True

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing requirements...")
    
    requirements_file = "requirements.txt"
    if not os.path.exists(requirements_file):
        print(f"❌ {requirements_file} not found")
        return False
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", requirements_file
        ])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def check_dependencies():
    """Check if all required dependencies are available"""
    print("\n🔍 Checking dependencies...")
    
    dependencies = [
        'flask',
        'openai',
        'faiss',
        'numpy',
        'tiktoken',
        'fitz',  # PyMuPDF
        'pandas'
    ]
    
    missing = []
    for dep in dependencies:
        try:
            importlib.import_module(dep)
            print(f"✓ {dep}")
        except ImportError:
            print(f"✗ {dep}")
            missing.append(dep)
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        return False
    
    print("✓ All dependencies available")
    return True

def check_environment():
    """Check if environment variables are set"""
    print("\n🔧 Checking environment...")
    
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
        return True
    else:
        print("❌ No API configuration found")
        print("\nPlease set one of the following:")
        print("1. OpenAI Direct:")
        print("   export OPENAI_API_KEY='your-key-here'")
        print("\n2. Azure OpenAI:")
        print("   export AZURE_OPENAI_ENDPOINT='your-endpoint'")
        print("   export AZURE_OPENAI_API_KEY='your-key-here'")
        print("\nOr run: python setup_env.py for interactive setup")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "data/embeddings",
        "data/metadata",
        "data/uploads"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ {directory}/")

def test_vector_search():
    """Test if vector search can be imported and initialized"""
    print("\n🧪 Testing vector search...")
    
    try:
        # Add current directory to path
        sys.path.insert(0, os.getcwd())
        
        from ml.vector_search import VectorSearch
        from ml.embedding_generator import EmbeddingGenerator
        
        # Test initialization
        embedding_gen = EmbeddingGenerator()
        vector_search = VectorSearch()
        
        print("✓ VectorSearch and EmbeddingGenerator imported successfully")
        print("✓ Components initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ Vector search test failed: {e}")
        return False

def main():
    """Run the complete setup"""
    print("🚀 Vector Search Setup")
    print("=" * 50)
    
    # Run all checks
    checks = [
        check_python_version,
        install_requirements,
        check_dependencies,
        check_environment,
        create_directories,
        test_vector_search
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        if check():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("✅ Setup completed successfully!")
        print("\nYou can now run:")
        print("  python test_vector_search.py    # Test the functionality")
        print("  python example_vector_search.py # See practical examples")
    else:
        print("❌ Setup incomplete. Please address the issues above.")
        print("\nCommon solutions:")
        print("1. Install missing dependencies: pip install -r requirements.txt")
        print("2. Set API keys (see configuration section)")
        print("3. Check Python version (3.8+ required)")

if __name__ == '__main__':
    main() 