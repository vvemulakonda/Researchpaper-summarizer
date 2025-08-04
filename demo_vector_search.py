#!/usr/bin/env python3
"""
Demo script for VectorSearch functionality
This demonstrates how to use the vector search with mock data
"""

import os
import sys
import numpy as np
import pickle
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def create_mock_embeddings(texts):
    """Create mock embeddings for given texts"""
    dimension = 1536
    embeddings = []
    
    for text in texts:
        # Create random embedding and normalize it
        embedding = np.random.randn(dimension).astype(np.float32)
        embedding = embedding / np.linalg.norm(embedding)
        embeddings.append(embedding.tolist())
    
    return embeddings

class MockVectorSearch:
    """Mock version of VectorSearch that works without API calls"""
    
    def __init__(self, index_path: str = "data/embeddings/faiss_index"):
        self.index_path = index_path
        self.metadata_path = "data/embeddings/metadata.pkl"
        self.index = None
        self.metadata = {}
        self.document_chunks = {}
        self.load_or_create_index()
    
    def load_or_create_index(self):
        """Load existing index or create new one"""
        try:
            if os.path.exists(self.index_path):
                import faiss
                self.index = faiss.read_index(self.index_path)
                self.load_metadata()
                print(f"Loaded existing FAISS index with {self.index.ntotal} vectors")
            else:
                # Create new index
                dimension = 1536
                import faiss
                self.index = faiss.IndexFlatIP(dimension)
                print(f"Created new FAISS index with dimension {dimension}")
        except Exception as e:
            print(f"Error loading index: {str(e)}")
            # Create new index as fallback
            dimension = 1536
            import faiss
            self.index = faiss.IndexFlatIP(dimension)
    
    def load_metadata(self):
        """Load metadata from pickle file"""
        try:
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
        except Exception as e:
            print(f"Error loading metadata: {str(e)}")
            self.metadata = {}
    
    def save_metadata(self):
        """Save metadata to pickle file"""
        try:
            os.makedirs(os.path.dirname(self.metadata_path), exist_ok=True)
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
        except Exception as e:
            print(f"Error saving metadata: {str(e)}")
    
    def save_index(self):
        """Save FAISS index to disk"""
        try:
            os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
            import faiss
            faiss.write_index(self.index, self.index_path)
            self.save_metadata()
        except Exception as e:
            print(f"Error saving index: {str(e)}")
    
    def add_document(self, doc_id: str, embeddings, chunks, metadata):
        """Add document embeddings to the index"""
        try:
            if not embeddings:
                raise ValueError("No embeddings provided")
            
            # Convert embeddings to numpy array
            embeddings_array = np.array(embeddings, dtype=np.float32)
            
            # Normalize embeddings for cosine similarity
            import faiss
            faiss.normalize_L2(embeddings_array)
            
            # Add to index
            start_idx = self.index.ntotal
            self.index.add(embeddings_array)
            
            # Store metadata
            self.metadata[doc_id] = {
                'start_idx': start_idx,
                'end_idx': start_idx + len(embeddings),
                'chunks': chunks,
                'metadata': metadata,
                'embedding_count': len(embeddings)
            }
            
            # Store chunks for retrieval
            self.document_chunks[doc_id] = chunks
            
            # Save to disk
            self.save_index()
            
            print(f"Added document {doc_id} with {len(embeddings)} embeddings")
            
        except Exception as e:
            raise Exception(f"Error adding document to index: {str(e)}")
    
    def search(self, query_embedding, top_k: int = 5):
        """Search for relevant chunks given a query embedding"""
        try:
            import faiss
            
            query_array = np.array([query_embedding], dtype=np.float32)
            faiss.normalize_L2(query_array)
            
            # Search index
            similarities, indices = self.index.search(query_array, min(top_k, self.index.ntotal))
            
            # Retrieve relevant chunks
            results = []
            for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
                if idx == -1:  # No more results
                    break
                
                # Find which document this index belongs to
                doc_id, chunk_idx = self._find_document_for_index(idx)
                
                if doc_id and chunk_idx is not None:
                    try:
                        chunk = self.document_chunks[doc_id][chunk_idx]
                        doc_metadata = self.metadata[doc_id]['metadata']
                        
                        results.append({
                            'chunk': chunk,
                            'similarity': float(similarity),
                            'doc_id': doc_id,
                            'chunk_index': chunk_idx,
                            'metadata': doc_metadata
                        })
                    except (KeyError, IndexError) as e:
                        print(f"Warning: Could not retrieve chunk for index {idx}: {e}")
                        continue
            
            return results
        
        except Exception as e:
            print(f"Error in search: {str(e)}")
            raise Exception(f"Error searching index: {str(e)}")
    
    def _find_document_for_index(self, index: int):
        """Find which document and chunk index a given index belongs to"""
        try:
            for doc_id, info in self.metadata.items():
                if info['start_idx'] <= index < info['end_idx']:
                    chunk_idx = index - info['start_idx']
                    return doc_id, chunk_idx
            return None, None
        except Exception as e:
            print(f"Error finding document for index {index}: {e}")
            return None, None
    
    def get_index_stats(self):
        """Get statistics about the index"""
        return {
            'total_vectors': self.index.ntotal,
            'dimension': self.index.d,
            'document_count': len(self.metadata),
            'index_type': type(self.index).__name__
        }

def demo_document_indexing():
    """Demo of indexing multiple documents"""
    print("📚 Document Indexing Demo")
    print("=" * 50)
    
    # Initialize vector search
    vector_search = MockVectorSearch()
    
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
        
        # Generate mock embeddings for content chunks
        embeddings = create_mock_embeddings(doc['content'])
        
        # Add to vector search index
        vector_search.add_document(
            doc_id=doc['id'],
            embeddings=embeddings,
            chunks=doc['content'],
            metadata=doc['metadata']
        )
        
        print(f"✓ Added {len(embeddings)} chunks to index")
    
    return vector_search

def demo_search_queries(vector_search):
    """Demo of different types of search queries"""
    print("\n🔍 Search Query Demo")
    print("=" * 50)
    
    # Test queries with mock embeddings
    queries = [
        ("What is machine learning?", create_mock_embeddings(["What is machine learning?"])[0]),
        ("How do neural networks work?", create_mock_embeddings(["How do neural networks work?"])[0]),
        ("What is data science?", create_mock_embeddings(["What is data science?"])[0])
    ]
    
    for query_text, query_embedding in queries:
        print(f"\nQuery: '{query_text}'")
        results = vector_search.search(query_embedding, top_k=2)
        
        for i, result in enumerate(results):
            print(f"  Result {i+1}:")
            print(f"    Similarity: {result['similarity']:.4f}")
            print(f"    Document: {result['metadata'].get('title', 'Unknown')}")
            print(f"    Chunk: {result['chunk'][:80]}...")
            print(f"    Author: {result['metadata'].get('author', 'Unknown')}")

def demo_index_statistics(vector_search):
    """Demo of getting index statistics"""
    print("\n📊 Index Statistics Demo")
    print("=" * 50)
    
    stats = vector_search.get_index_stats()
    print(f"Total vectors: {stats['total_vectors']}")
    print(f"Dimension: {stats['dimension']}")
    print(f"Document count: {stats['document_count']}")
    print(f"Index type: {stats['index_type']}")

def main():
    """Run the vector search demo"""
    print("🚀 Vector Search Demo")
    print("=" * 50)
    
    try:
        # Run demos
        vector_search = demo_document_indexing()
        demo_search_queries(vector_search)
        demo_index_statistics(vector_search)
        
        print("\n✅ Demo completed successfully!")
        print("\nThis demonstrates how the vector search works.")
        print("In a real application, you would:")
        print("1. Use real embeddings from OpenAI or other providers")
        print("2. Process actual documents and text chunks")
        print("3. Implement more sophisticated search algorithms")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main() 