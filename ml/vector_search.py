import faiss
import numpy as np
import pickle
import os
import json
from typing import List, Dict, Any
from ml.embedding_generator import EmbeddingGenerator

class VectorSearch:
    def __init__(self, index_path: str = "data/embeddings/faiss_index"):
        self.index_path = index_path
        self.metadata_path = "data/embeddings/metadata.pkl"
        self.embedding_gen = EmbeddingGenerator()
        self.index = None
        self.metadata = {}
        self.document_chunks = {}
        self.load_or_create_index()
    
    def load_or_create_index(self):
        """Load existing index or create new one"""
        try:
            if os.path.exists(self.index_path):
                self.index = faiss.read_index(self.index_path)
                self.load_metadata()
                print(f"Loaded existing FAISS index with {self.index.ntotal} vectors")
            else:
                # Create new index
                dimension = self.embedding_gen.get_embedding_dimension()
                self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
                print(f"Created new FAISS index with dimension {dimension}")
        except Exception as e:
            print(f"Error loading index: {str(e)}")
            # Create new index as fallback
            dimension = self.embedding_gen.get_embedding_dimension()
            self.index = faiss.IndexFlatIP(dimension)
    
    def load_metadata(self):
        """Load metadata from pickle file"""
        try:
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                
                # Load chunks from metadata
                for doc_id, info in self.metadata.items():
                    if 'chunks' in info:
                        self.document_chunks[doc_id] = info['chunks']
                        print(f"Loaded {len(info['chunks'])} chunks for document {doc_id}")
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
            faiss.write_index(self.index, self.index_path)
            self.save_metadata()
        except Exception as e:
            print(f"Error saving index: {str(e)}")
    
    def add_document(self, doc_id: str, embeddings: List[List[float]], chunks: List[str], metadata: Dict):
        """Add document embeddings to the index"""
        try:
            if not embeddings:
                raise ValueError("No embeddings provided")
            
            # Convert embeddings to numpy array
            embeddings_array = np.array(embeddings, dtype=np.float32)
            
            # Normalize embeddings for cosine similarity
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
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant chunks given a query"""
        try:
            # Generate embedding for query
            query_embedding = self.embedding_gen.generate_single_embedding(query)
            query_array = np.array([query_embedding], dtype=np.float32)
            faiss.normalize_L2(query_array)
            
            # Search index
            similarities, indices = self.index.search(query_array, min(top_k, self.index.ntotal))
            
            # Debug info
            print(f"Search results - similarities: {similarities[0]}, indices: {indices[0]}")
            print(f"Available document IDs: {list(self.metadata.keys())}")
            print(f"Available chunks: {list(self.document_chunks.keys())}")
            
            # Retrieve relevant chunks
            results = []
            for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
                if idx == -1:  # No more results
                    break
                
                # Find which document this index belongs to
                doc_id, chunk_idx = self._find_document_for_index(idx)
                print(f"Index {idx} -> doc_id: {doc_id}, chunk_idx: {chunk_idx}")
                
                if doc_id and chunk_idx is not None:
                    try:
                        chunk = self.document_chunks[doc_id][chunk_idx]
                        doc_metadata = self.metadata[doc_id]['metadata']
                        
                        results.append({
                            'chunk': chunk,
                            'similarity': float(similarity),
                            'doc_id': doc_id,
                            'chunk_index': int(chunk_idx),
                            'metadata': doc_metadata
                        })
                    except (KeyError, IndexError) as e:
                        print(f"Warning: Could not retrieve chunk for index {idx}: {e}")
                        continue
            
            return results
        
        except Exception as e:
            print(f"Error in search: {str(e)}")
            raise Exception(f"Error searching index: {str(e)}")
    
    def _find_document_for_index(self, index: int) -> tuple:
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
    
    def find_related_papers(self, doc_id: str, top_k: int = 5) -> List[Dict]:
        """Find papers similar to a given document"""
        try:
            if doc_id not in self.metadata:
                raise ValueError(f"Document {doc_id} not found in index")
            
            # Get document embeddings
            doc_info = self.metadata[doc_id]
            start_idx = doc_info['start_idx']
            end_idx = doc_info['end_idx']
            
            # Use the first chunk as representative
            representative_chunk = doc_info['chunks'][0]
            query_embedding = self.embedding_gen.generate_single_embedding(representative_chunk)
            query_array = np.array([query_embedding], dtype=np.float32)
            faiss.normalize_L2(query_array)
            
            # Search for similar documents
            similarities, indices = self.index.search(query_array, min(top_k * 2, self.index.ntotal))
            
            related_papers = []
            for similarity, idx in zip(similarities[0], indices[0]):
                if idx == -1:
                    break
                
                doc_id_found, _ = self._find_document_for_index(idx)
                if doc_id_found and doc_id_found != doc_id:
                    doc_metadata = self.metadata[doc_id_found]['metadata']
                    related_papers.append({
                        'doc_id': doc_id_found,
                        'similarity': float(similarity),
                        'metadata': doc_metadata
                    })
                    
                    if len(related_papers) >= top_k:
                        break
            
            return related_papers
        
        except Exception as e:
            raise Exception(f"Error finding related papers: {str(e)}")
    
    def get_document_chunks(self, doc_id: str) -> List[str]:
        """Get all chunks for a specific document"""
        if doc_id in self.document_chunks:
            return self.document_chunks[doc_id]
        return []
    
    def get_index_stats(self) -> Dict:
        """Get statistics about the index"""
        return {
            'total_vectors': self.index.ntotal,
            'dimension': self.index.d,
            'document_count': len(self.metadata),
            'index_type': type(self.index).__name__
        }
    
    def remove_document(self, doc_id: str):
        """Remove a document from the index (Note: FAISS doesn't support deletion easily)"""
        # This is a simplified implementation
        # In production, you might want to rebuild the index
        if doc_id in self.metadata:
            del self.metadata[doc_id]
            if doc_id in self.document_chunks:
                del self.document_chunks[doc_id]
            self.save_metadata()
            print(f"Removed document {doc_id} metadata (index rebuild required for full removal)") 