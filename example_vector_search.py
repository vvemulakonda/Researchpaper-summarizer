#!/usr/bin/env python3
"""
Example usage of VectorSearch for document similarity and retrieval
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def example_document_indexing():
    """Example of indexing multiple documents"""
    print("📚 Document Indexing Example")
    print("=" * 50)
    
    from ml.vector_search import VectorSearch
    from ml.embedding_generator import EmbeddingGenerator
    
    # Initialize components
    vector_search = VectorSearch()
    embedding_gen = EmbeddingGenerator()
    
    # Sample documents
    documents = [
        {
            "id": "doc_001",
            "title": "Introduction to Machine Learning",
            "content": [
                "Machine learning is a subset of artificial intelligence.",
                "It focuses on algorithms that can learn from data.",
                "Supervised learning uses labeled training data.",
                "Unsupervised learning finds patterns in unlabeled data."
            ],
            "metadata": {
                "author": "Dr. Smith",
                "year": 2023,
                "category": "AI/ML"
            }
        },
        {
            "id": "doc_002", 
            "title": "Deep Learning Fundamentals",
            "content": [
                "Deep learning uses neural networks with multiple layers.",
                "Convolutional neural networks excel at image processing.",
                "Recurrent neural networks handle sequential data.",
                "Transformers have revolutionized natural language processing."
            ],
            "metadata": {
                "author": "Prof. Johnson",
                "year": 2024,
                "category": "AI/ML"
            }
        },
        {
            "id": "doc_003",
            "title": "Data Science Applications",
            "content": [
                "Data science combines statistics, programming, and domain expertise.",
                "Exploratory data analysis reveals patterns and insights.",
                "Feature engineering improves model performance.",
                "Model evaluation ensures reliable predictions."
            ],
            "metadata": {
                "author": "Dr. Brown",
                "year": 2023,
                "category": "Data Science"
            }
        }
    ]
    
    # Index each document
    for doc in documents:
        print(f"Indexing document: {doc['title']}")
        
        # Generate embeddings for content chunks
        embeddings = embedding_gen.generate_embeddings(doc['content'])
        
        # Add to vector search index
        vector_search.add_document(
            doc_id=doc['id'],
            embeddings=embeddings,
            chunks=doc['content'],
            metadata=doc['metadata']
        )
        
        print(f"✓ Added {len(embeddings)} chunks to index")
    
    return vector_search

def example_search_queries(vector_search):
    """Example of different types of search queries"""
    print("\n🔍 Search Query Examples")
    print("=" * 50)
    
    # Test queries
    queries = [
        "What is machine learning?",
        "How do neural networks work?",
        "What is data science?",
        "Tell me about deep learning"
    ]
    
    for query in queries:
        print(f"\nQuery: '{query}'")
        results = vector_search.search(query, top_k=2)
        
        for i, result in enumerate(results):
            print(f"  Result {i+1}:")
            print(f"    Similarity: {result['similarity']:.4f}")
            print(f"    Document: {result['metadata']['title']}")
            print(f"    Chunk: {result['chunk'][:80]}...")
            print(f"    Author: {result['metadata']['author']}")

def example_find_related_documents(vector_search):
    """Example of finding related documents"""
    print("\n📚 Related Documents Example")
    print("=" * 50)
    
    # Find documents related to the first document
    doc_id = "doc_001"
    related = vector_search.find_related_papers(doc_id, top_k=2)
    
    print(f"Documents related to '{doc_id}':")
    for i, paper in enumerate(related):
        print(f"  {i+1}. {paper['metadata']['title']}")
        print(f"     Similarity: {paper['similarity']:.4f}")
        print(f"     Author: {paper['metadata']['author']}")

def example_index_statistics(vector_search):
    """Example of getting index statistics"""
    print("\n📊 Index Statistics")
    print("=" * 50)
    
    stats = vector_search.get_index_stats()
    print(f"Total vectors: {stats['total_vectors']}")
    print(f"Dimension: {stats['dimension']}")
    print(f"Document count: {stats['document_count']}")
    print(f"Index type: {stats['index_type']}")

def main():
    """Run the vector search example"""
    print("🚀 Vector Search Example")
    print("=" * 50)
    
    # Check environment
    openai_key = os.getenv('OPENAI_API_KEY')
    azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    azure_key = os.getenv('AZURE_OPENAI_API_KEY')
    
    if not (openai_key or (azure_endpoint and azure_key)):
        print("❌ No API configuration found!")
        print("Please set your OpenAI API key:")
        print("  export OPENAI_API_KEY='your-key-here'")
        print("Or run: python setup_env.py")
        return
    
    try:
        # Run examples
        vector_search = example_document_indexing()
        example_search_queries(vector_search)
        example_find_related_documents(vector_search)
        example_index_statistics(vector_search)
        
        print("\n✅ Example completed successfully!")
        print("\nThe vector search is now ready to use in your application.")
        
    except Exception as e:
        print(f"❌ Example failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main() 