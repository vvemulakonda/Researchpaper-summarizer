import openai
import os
import numpy as np
from typing import List
import tiktoken

class EmbeddingGenerator:
    def __init__(self, model_name: str = "text-embedding-3-small"):
        self.model_name = model_name
        
        # Check if using Azure OpenAI
        azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        azure_api_key = os.getenv('AZURE_OPENAI_API_KEY')
        
        if azure_endpoint and azure_api_key:
            # Use Azure OpenAI
            self.client = openai.AzureOpenAI(
                azure_endpoint=azure_endpoint,
                api_key=azure_api_key,
                api_version="2024-12-01-preview"
            )
            # Use deployment name if specified, otherwise use model name
            deployment_name = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME')
            if deployment_name:
                self.model_name = deployment_name
            print("Using Azure OpenAI for embeddings")
        else:
            # Use OpenAI directly
            openai_api_key = os.getenv('OPENAI_API_KEY')
            if not openai_api_key:
                print("❌ No OpenAI API key found!")
                print("Please set one of the following environment variables:")
                print("- OPENAI_API_KEY for OpenAI direct access")
                print("- AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY for Azure OpenAI")
                raise ValueError("Either AZURE_OPENAI_API_KEY or OPENAI_API_KEY must be set")
            
            self.client = openai.OpenAI(api_key=openai_api_key)
            print("Using OpenAI directly for embeddings")
        
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts"""
        try:
            # Tokenize and truncate texts if needed
            processed_texts = []
            for text in texts:
                tokens = self.encoding.encode(text)
                if len(tokens) > 8191:  # OpenAI's limit
                    # Truncate to fit within token limit
                    truncated_tokens = tokens[:8191]
                    truncated_text = self.encoding.decode(truncated_tokens)
                    processed_texts.append(truncated_text)
                else:
                    processed_texts.append(text)
            
            # Generate embeddings
            response = self.client.embeddings.create(
                model=self.model_name,
                input=processed_texts
            )
            
            # Extract embeddings
            embeddings = [embedding.embedding for embedding in response.data]
            return embeddings
        
        except Exception as e:
            raise Exception(f"Error generating embeddings: {str(e)}")
    
    def generate_single_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        try:
            # Tokenize and truncate if needed
            tokens = self.encoding.encode(text)
            if len(tokens) > 8191:
                truncated_tokens = tokens[:8191]
                text = self.encoding.decode(truncated_tokens)
            
            response = self.client.embeddings.create(
                model=self.model_name,
                input=[text]
            )
            
            return response.data[0].embedding
        
        except Exception as e:
            raise Exception(f"Error generating single embedding: {str(e)}")
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings for this model"""
        # text-embedding-3-small has 1536 dimensions
        return 1536
    
    def batch_generate_embeddings(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """Generate embeddings in batches to handle large datasets"""
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            batch_embeddings = self.generate_embeddings(batch)
            all_embeddings.extend(batch_embeddings)
        
        return all_embeddings
    
    def compute_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Compute cosine similarity between two embeddings"""
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # Normalize vectors
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            # Compute cosine similarity
            similarity = np.dot(vec1, vec2) / (norm1 * norm2)
            return float(similarity)
        
        except Exception as e:
            raise Exception(f"Error computing similarity: {str(e)}")
    
    def find_most_similar(self, query_embedding: List[float], candidate_embeddings: List[List[float]], top_k: int = 5) -> List[tuple]:
        """Find the most similar embeddings to a query embedding"""
        try:
            similarities = []
            for i, candidate in enumerate(candidate_embeddings):
                similarity = self.compute_similarity(query_embedding, candidate)
                similarities.append((i, similarity))
            
            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            return similarities[:top_k]
        
        except Exception as e:
            raise Exception(f"Error finding most similar embeddings: {str(e)}") 