#!/usr/bin/env python3
"""
Script to update deployment name in .env file
"""

import os
from dotenv import load_dotenv

def update_deployment():
    """Update deployment name in .env file"""
    print("🔧 Updating Azure OpenAI Deployment Configuration")
    print("=" * 60)
    
    # Load current .env
    load_dotenv()
    
    print("Current configuration:")
    print(f"Endpoint: {os.getenv('AZURE_OPENAI_ENDPOINT', 'Not set')}")
    print(f"API Key: {'Set' if os.getenv('AZURE_OPENAI_API_KEY') else 'Not set'}")
    print(f"Deployment: {os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME', 'Not set')}")
    
    print("\nThe 404 error indicates you need to deploy an embedding model.")
    print("\nSteps to fix:")
    print("1. Go to Azure Portal → chatbot-rag-v1-resource")
    print("2. Click 'Model deployments'")
    print("3. Deploy 'text-embedding-3-small'")
    print("4. Note the deployment name")
    print("5. Enter it below")
    
    deployment_name = input("\nEnter your embedding model deployment name: ").strip()
    
    if not deployment_name:
        print("❌ No deployment name provided")
        return
    
    # Read current .env content
    with open('.env', 'r') as f:
        env_content = f.read()
    
    # Add or update deployment name
    if 'AZURE_OPENAI_DEPLOYMENT_NAME' in env_content:
        # Update existing deployment name
        lines = env_content.split('\n')
        for i, line in enumerate(lines):
            if line.startswith('AZURE_OPENAI_DEPLOYMENT_NAME='):
                lines[i] = f'AZURE_OPENAI_DEPLOYMENT_NAME={deployment_name}'
                break
        env_content = '\n'.join(lines)
    else:
        # Add deployment name
        env_content += f'\nAZURE_OPENAI_DEPLOYMENT_NAME={deployment_name}\n'
    
    # Write updated .env file
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print(f"\n✅ Deployment name updated: {deployment_name}")
    print("\nYou can now test the API:")
    print("  python test_vector_search.py")

if __name__ == '__main__':
    update_deployment() 