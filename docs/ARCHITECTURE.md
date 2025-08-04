# AI Research Assistant - Architecture

## System Overview

The AI Research Assistant is a full-stack web application that implements Retrieval Augmented Generation (RAG) for academic document analysis. The system allows users to upload PDF documents, ask questions, and receive AI-generated answers with proper citations.

## Architecture Components

### 1. Frontend (HTML/CSS/JavaScript)
- **Location**: `frontend/`
- **Technology**: Vanilla JavaScript, HTML5, CSS3
- **Features**:
  - Drag-and-drop file upload
  - Real-time progress tracking
  - Interactive question interface
  - Citation display
  - Related papers modal

### 2. Backend (Flask API)
- **Location**: `backend/`
- **Technology**: Python Flask, Flask-CORS
- **API Endpoints**:
  - `POST /upload` - File upload and processing
  - `POST /ask` - Question answering
  - `GET /documents` - List uploaded documents
  - `GET /related/<doc_id>` - Find related papers
  - `GET /health` - Health check

### 3. Machine Learning Modules
- **Location**: `ml/`
- **Components**:
  - `pdf_parser.py` - PDF text extraction and chunking
  - `embedding_generator.py` - OpenAI embedding generation
  - `vector_search.py` - FAISS vector similarity search
  - `rag_engine.py` - GPT-4 answer generation
  - `citation_generator.py` - APA/MLA citation formatting

### 4. Data Storage
- **Location**: `data/`
- **Components**:
  - `uploads/` - Original PDF files
  - `embeddings/` - FAISS index and metadata
  - `metadata/` - Document metadata JSON files

## Data Flow

### 1. Document Upload Process
```
User Upload → Flask Route → PDF Parser → Text Chunks → Embeddings → FAISS Index
```

### 2. Question Answering Process
```
User Question → Embedding → FAISS Search → Relevant Chunks → RAG Engine → Answer + Citations
```

### 3. Related Papers Process
```
Document ID → Representative Chunk → Embedding → FAISS Search → Similar Documents
```

## Key Technologies

### OpenAI Integration
- **GPT-4**: Answer generation with context
- **text-embedding-ada-002**: Vector embeddings (1536 dimensions)
- **Tokenization**: tiktoken for text processing

### Vector Search (FAISS)
- **Index Type**: IndexFlatIP (Inner Product for cosine similarity)
- **Normalization**: L2 normalization for cosine similarity
- **Metadata**: Pickle storage for document mapping

### PDF Processing
- **PyMuPDF**: Text extraction and metadata parsing
- **Chunking**: Overlapping chunks (1000 tokens, 200 overlap)
- **Cleaning**: Text normalization and formatting

## Security Considerations

1. **File Validation**: PDF-only uploads with size limits
2. **API Key Security**: Environment variable storage
3. **CORS Configuration**: Proper cross-origin handling
4. **Input Sanitization**: Text cleaning and validation

## Performance Optimizations

1. **Batch Processing**: Embedding generation in batches
2. **Caching**: FAISS index persistence
3. **Async Processing**: Non-blocking file uploads
4. **Memory Management**: Efficient chunk processing

## Scalability Features

1. **Modular Design**: Separate components for easy scaling
2. **Stateless API**: RESTful design for horizontal scaling
3. **Index Management**: FAISS supports large-scale vectors
4. **Configuration**: Environment-based settings

## Error Handling

1. **Graceful Degradation**: Fallback responses for failures
2. **User Feedback**: Clear error messages
3. **Logging**: Comprehensive error tracking
4. **Validation**: Input and output validation

## Future Enhancements

1. **Database Integration**: PostgreSQL for metadata
2. **Authentication**: User management system
3. **Advanced Search**: Filters and sorting
4. **Export Features**: PDF/Word document generation
5. **Collaboration**: Multi-user document sharing 