# Vector Search Implementation

This document explains how to use the vector search functionality in this project.

## Overview

The vector search implementation provides:
- **Document indexing**: Add documents with their embeddings to a FAISS index
- **Semantic search**: Find relevant document chunks based on query similarity
- **Metadata storage**: Store document metadata and chunk information
- **Persistence**: Save and load the index and metadata from disk

## Quick Start

### 1. Setup Environment

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
python setup_env.py
```

### 2. Test the Implementation

```bash
# Run offline tests (no API required)
python test_vector_search_offline.py

# Run demo with mock data
python demo_vector_search.py

# Run full tests (requires API key)
python test_vector_search.py
```

## Core Components

### VectorSearch Class

The main class for vector search operations:

```python
from ml.vector_search import VectorSearch

# Initialize
vector_search = VectorSearch()

# Add a document
embeddings = embedding_generator.generate_embeddings(chunks)
vector_search.add_document(
    doc_id="doc_001",
    embeddings=embeddings,
    chunks=chunks,
    metadata={"title": "My Document", "author": "John Doe"}
)

# Search for relevant chunks
results = vector_search.search("What is machine learning?", top_k=5)

# Get index statistics
stats = vector_search.get_index_stats()
```

### EmbeddingGenerator Class

Handles embedding generation using OpenAI or Azure OpenAI:

```python
from ml.embedding_generator import EmbeddingGenerator

# Initialize
embedding_gen = EmbeddingGenerator()

# Generate embeddings for multiple texts
embeddings = embedding_gen.generate_embeddings(["text1", "text2", "text3"])

# Generate single embedding
embedding = embedding_gen.generate_single_embedding("query text")
```

## API Configuration

### OpenAI Direct

Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your-openai-api-key"
```

### Azure OpenAI

Set Azure OpenAI credentials:

```bash
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
export AZURE_OPENAI_API_KEY="your-azure-api-key"
```

Or use the interactive setup:

```bash
python setup_env.py
```

## Usage Examples

### Basic Document Indexing

```python
from ml.vector_search import VectorSearch
from ml.embedding_generator import EmbeddingGenerator

# Initialize components
vector_search = VectorSearch()
embedding_gen = EmbeddingGenerator()

# Document to index
doc_id = "research_paper_001"
chunks = [
    "Machine learning is a subset of artificial intelligence.",
    "It focuses on algorithms that can learn from data.",
    "Supervised learning uses labeled training data."
]
metadata = {
    "title": "Introduction to Machine Learning",
    "author": "Dr. Smith",
    "year": 2023
}

# Generate embeddings
embeddings = embedding_gen.generate_embeddings(chunks)

# Add to index
vector_search.add_document(doc_id, embeddings, chunks, metadata)
```

### Semantic Search

```python
# Search for relevant content
query = "What is supervised learning?"
results = vector_search.search(query, top_k=3)

for result in results:
    print(f"Similarity: {result['similarity']:.4f}")
    print(f"Chunk: {result['chunk']}")
    print(f"Document: {result['metadata']['title']}")
    print(f"Author: {result['metadata']['author']}")
    print("---")
```

### Finding Related Documents

```python
# Find documents similar to a given document
related = vector_search.find_related_papers("research_paper_001", top_k=5)

for paper in related:
    print(f"Document: {paper['metadata']['title']}")
    print(f"Similarity: {paper['similarity']:.4f}")
    print("---")
```

### Index Management

```python
# Get index statistics
stats = vector_search.get_index_stats()
print(f"Total vectors: {stats['total_vectors']}")
print(f"Document count: {stats['document_count']}")

# Get all chunks for a document
chunks = vector_search.get_document_chunks("research_paper_001")

# Remove a document (metadata only, requires index rebuild for full removal)
vector_search.remove_document("research_paper_001")
```

## File Structure

```
data/
├── embeddings/
│   ├── faiss_index          # FAISS vector index
│   └── metadata.pkl         # Document metadata
├── metadata/                # Additional metadata files
└── uploads/                 # Uploaded documents
```

## Configuration

### Index Settings

The vector search uses FAISS with the following configuration:
- **Index Type**: `IndexFlatIP` (Inner Product for cosine similarity)
- **Embedding Dimension**: 1536 (OpenAI text-embedding-3-small)
- **Normalization**: L2 normalization for cosine similarity

### Storage

- **Index Path**: `data/embeddings/faiss_index`
- **Metadata Path**: `data/embeddings/metadata.pkl`
- **Auto-save**: Index and metadata are automatically saved after each operation

## Troubleshooting

### Common Issues

1. **API Authentication Error**
   ```
   Error code: 401 - Access denied due to invalid subscription key
   ```
   **Solution**: Check your API key and endpoint configuration

2. **Missing Dependencies**
   ```
   ModuleNotFoundError: No module named 'faiss'
   ```
   **Solution**: Install dependencies with `pip install -r requirements.txt`

3. **Index Loading Error**
   ```
   Error loading index: [Errno 2] No such file or directory
   ```
   **Solution**: The index will be created automatically on first use

4. **Memory Issues with Large Datasets**
   - Consider using batch processing
   - Use `batch_generate_embeddings()` for large document sets
   - Monitor memory usage with large indices

### Performance Tips

1. **Batch Processing**: Use `batch_generate_embeddings()` for large datasets
2. **Chunk Size**: Optimal chunk size is 512-1024 tokens
3. **Index Type**: For large datasets, consider using `IndexIVFFlat` instead of `IndexFlatIP`
4. **Persistence**: The index is automatically saved, but you can call `save_index()` explicitly

## Advanced Usage

### Custom Embedding Models

You can modify the `EmbeddingGenerator` to use different models:

```python
# For different OpenAI models
embedding_gen = EmbeddingGenerator(model_name="text-embedding-ada-002")

# For local models (requires sentence-transformers)
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
```

### Custom Index Types

For large-scale applications, consider using different FAISS index types:

```python
import faiss

# For large datasets with approximate search
dimension = 1536
nlist = 100  # number of clusters
quantizer = faiss.IndexFlatIP(dimension)
index = faiss.IndexIVFFlat(quantizer, dimension, nlist)
```

### Integration with Web Applications

The vector search can be integrated into Flask applications:

```python
from flask import Flask, request, jsonify
from ml.vector_search import VectorSearch

app = Flask(__name__)
vector_search = VectorSearch()

@app.route('/search', methods=['POST'])
def search():
    query = request.json['query']
    results = vector_search.search(query, top_k=5)
    return jsonify(results)
```

## Testing

Run the test suite to verify functionality:

```bash
# Offline tests (no API required)
python test_vector_search_offline.py

# Full tests (requires API key)
python test_vector_search.py

# Demo with mock data
python demo_vector_search.py
```

## Contributing

When modifying the vector search:

1. Update tests in `test_vector_search.py`
2. Add new functionality to the appropriate class
3. Update this documentation
4. Test with both mock and real data

## License

This implementation is part of the AI Research Assistant project. 