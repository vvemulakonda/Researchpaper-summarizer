#!/usr/bin/env python3
"""
Setup script for AI Research Assistant
"""

import os
import subprocess
import sys

def create_directories():
    """Create necessary directories"""
    directories = [
        'data/uploads',
        'data/embeddings', 
        'data/metadata',
        'docs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("✗ Failed to install dependencies")
        return False
    return True

def check_openai_key():
    """Check if OpenAI API key is set"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("⚠️  Warning: OPENAI_API_KEY environment variable not set")
        print("   Please set your OpenAI API key:")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        return False
    else:
        print("✓ OpenAI API key is configured")
        return True

def main():
    """Main setup function"""
    print("🚀 Setting up AI Research Assistant...")
    print()
    
    # Create directories
    print("Creating directories...")
    create_directories()
    print()
    
    # Install dependencies
    print("Installing dependencies...")
    if not install_dependencies():
        print("Setup failed. Please check the error messages above.")
        return
    print()
    
    # Check OpenAI key
    print("Checking configuration...")
    check_openai_key()
    print()
    
    print("✅ Setup complete!")
    print()
    print("To run the application:")
    print("1. Set your OpenAI API key: export OPENAI_API_KEY='your-key-here'")
    print("2. Start the backend: python backend/app.py")
    print("3. Open frontend/index.html in your browser")
    print()
    print("For more information, see README.md")

if __name__ == '__main__':
    main() 