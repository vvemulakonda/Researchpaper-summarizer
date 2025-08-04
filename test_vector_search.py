#!/usr/bin/env python3
"""
Test script for vector search functionality
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(__file__))

from ml.vector_search import VectorSearch

def test_vector_search():
    """Test the vector search functionality"""
    print("Testing Vector Search...")
    print("=" * 50)
    
    try:
        # Initialize vector search
        vector_search = VectorSearch()
        
        # Get index stats
        stats = vector_search.get_index_stats()
        print(f"Index stats: {stats}")
        
        # Test search with a simple query
        query = "Can you give me info on this"
        print(f"\nSearching for: '{query}'")
        
        results = vector_search.search(query, top_k=5)
        
        print(f"\nSearch results:")
        print(f"Found {len(results)} results")
        
        for i, result in enumerate(results):
            print(f"\nResult {i+1}:")
            print(f"  Similarity: {result['similarity']:.4f}")
            print(f"  Doc ID: {result['doc_id']}")
            print(f"  Chunk Index: {result['chunk_index']}")
            print(f"  Chunk Preview: {result['chunk'][:100]}...")
            print(f"  Metadata: {result['metadata']}")
        
        if not results:
            print("\n❌ No results found!")
            print("This might indicate:")
            print("1. The index is empty")
            print("2. The embeddings weren't saved properly")
            print("3. The search query is too specific")
            
            # Check if we have any documents
            print(f"\nAvailable document IDs: {list(vector_search.metadata.keys())}")
            print(f"Available chunks: {list(vector_search.document_chunks.keys())}")
            
            # Try a more generic query
            print(f"\nTrying generic query: 'information'")
            generic_results = vector_search.search("information", top_k=5)
            print(f"Generic search found {len(generic_results)} results")
            
    except Exception as e:
        print(f"❌ Error testing vector search: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_vector_search() 