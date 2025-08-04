#!/usr/bin/env python3
"""
Test script to check environment variable loading
"""

import os
from dotenv import load_dotenv

print("Testing environment variable loading...")
print("=" * 50)

# Load .env file
load_dotenv()

# Check for OpenAI API key
openai_key = os.getenv('OPENAI_API_KEY')
if openai_key:
    print(f"✓ OPENAI_API_KEY is set (length: {len(openai_key)})")
    print(f"  First 10 chars: {openai_key[:10]}...")
else:
    print("✗ OPENAI_API_KEY is not set")

# Check for Azure OpenAI configuration
azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
azure_key = os.getenv('AZURE_OPENAI_API_KEY')

if azure_endpoint:
    print(f"✓ AZURE_OPENAI_ENDPOINT is set: {azure_endpoint}")
else:
    print("✗ AZURE_OPENAI_ENDPOINT is not set")

if azure_key:
    print(f"✓ AZURE_OPENAI_API_KEY is set (length: {len(azure_key)})")
    print(f"  First 10 chars: {azure_key[:10]}...")
else:
    print("✗ AZURE_OPENAI_API_KEY is not set")

# Check for other optional Azure settings
azure_deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
azure_embedding_deployment = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME')

if azure_deployment:
    print(f"✓ AZURE_OPENAI_DEPLOYMENT_NAME is set: {azure_deployment}")
else:
    print("✗ AZURE_OPENAI_DEPLOYMENT_NAME is not set")

if azure_embedding_deployment:
    print(f"✓ AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME is set: {azure_embedding_deployment}")
else:
    print("✗ AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME is not set")

print("\n" + "=" * 50)

# Check if we have any API configuration
if openai_key or (azure_endpoint and azure_key):
    print("✅ API configuration found!")
    if openai_key:
        print("Using OpenAI Direct API")
    else:
        print("Using Azure OpenAI")
else:
    print("❌ No API configuration found!")
    print("\nPlease check your .env file contains one of:")
    print("1. OPENAI_API_KEY=your-key-here")
    print("2. AZURE_OPENAI_ENDPOINT=your-endpoint")
    print("   AZURE_OPENAI_API_KEY=your-key-here") 