#!/usr/bin/env python3
"""
Run script for AI Research Assistant
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_api_configuration():
    """Check if API configuration is set"""
    # Check for OpenAI direct API
    openai_key = os.getenv('OPENAI_API_KEY')
    
    # Check for Azure OpenAI
    azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    azure_key = os.getenv('AZURE_OPENAI_API_KEY')
    
    if openai_key:
        print("✓ OpenAI API key is configured")
        return True
    elif azure_endpoint and azure_key:
        print("✓ Azure OpenAI is configured")
        print(f"  Endpoint: {azure_endpoint}")
        return True
    else:
        print("❌ No API configuration found!")
        print("\nPlease set one of the following:")
        print("\nOption 1 - OpenAI Direct:")
        print("export OPENAI_API_KEY='your-openai-api-key-here'")
        print("\nOption 2 - Azure OpenAI:")
        print("export AZURE_OPENAI_ENDPOINT='https://your-resource.openai.azure.com/'")
        print("export AZURE_OPENAI_API_KEY='your-azure-api-key-here'")
        print("\nOptional Azure settings:")
        print("export AZURE_OPENAI_DEPLOYMENT_NAME='your-gpt-4-deployment'")
        print("export AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME='your-embedding-deployment'")
        return False

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import openai
        import fitz
        import faiss
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies:")
        print("pip install -r requirements.txt")
        return False

def start_backend():
    """Start the Flask backend server"""
    print("🚀 Starting AI Research Assistant backend...")
    
    try:
        # Change to the project directory
        os.chdir(Path(__file__).parent)
        
        # Import and start the Flask app directly
        sys.path.insert(0, str(Path(__file__).parent))
        from backend.app import create_app
        
        app = create_app()
        app.run(debug=True, host='0.0.0.0', port=5001)
        
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return False
    except KeyboardInterrupt:
        print("\n👋 Backend stopped by user")
        return True

def open_frontend():
    """Open the frontend in browser"""
    frontend_path = Path(__file__).parent / 'frontend' / 'index.html'
    
    if frontend_path.exists():
        print(f"🌐 Opening frontend: {frontend_path}")
        webbrowser.open(f'file://{frontend_path.absolute()}')
    else:
        print(f"❌ Frontend not found at: {frontend_path}")

def main():
    """Main run function"""
    print("🤖 AI Research Assistant")
    print("=" * 40)
    
    # Check prerequisites
    if not check_api_configuration():
        return
    
    if not check_dependencies():
        return
    
    print("✅ All checks passed!")
    print()
    
    # Start backend
    print("Starting backend server...")
    print("The application will be available at:")
    print("- Backend API: http://localhost:5001")
    print("- Frontend: file://frontend/index.html")
    print()
    print("Press Ctrl+C to stop the server")
    print()
    
    # Open frontend in browser
    open_frontend()
    
    # Start backend (this will block)
    start_backend()

if __name__ == '__main__':
    main() 