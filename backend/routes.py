from flask import Blueprint, request, jsonify, current_app, send_from_directory
import os
import uuid
import json
from werkzeug.utils import secure_filename
from ml.pdf_parser import PDFParser
from ml.embedding_generator import EmbeddingGenerator
from ml.vector_search import VectorSearch
from ml.rag_engine import RAGEngine
from ml.citation_generator import CitationGenerator

main_bp = Blueprint('main', __name__)

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@main_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload and process PDF files"""
    try:
        print(f"Upload request received. Files: {list(request.files.keys())}")
        
        if 'file' not in request.files:
            print("No file in request.files")
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        print(f"File received: {file.filename}, size: {len(file.read()) if file else 'N/A'}")
        file.seek(0)  # Reset file pointer after reading
        
        if file.filename == '':
            print("Empty filename")
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Generate unique filename
            doc_id = str(uuid.uuid4())
            filename = secure_filename(file.filename)
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{doc_id}_{filename}")
            
            # Save file
            file.save(filepath)
            
            # Parse PDF
            parser = PDFParser()
            chunks, metadata = parser.parse_pdf(filepath)
            
            # Generate embeddings
            embedding_gen = EmbeddingGenerator()
            embeddings = embedding_gen.generate_embeddings(chunks)
            
            # Store in vector index
            vector_search = VectorSearch()
            vector_search.add_document(doc_id, embeddings, chunks, metadata)
            
            # Save metadata
            metadata_file = os.path.join(current_app.config['METADATA_FOLDER'], f"{doc_id}.json")
            with open(metadata_file, 'w') as f:
                json.dump({
                    'doc_id': doc_id,
                    'filename': filename,
                    'chunks_count': len(chunks),
                    'metadata': metadata
                }, f)
            
            return jsonify({
                'success': True,
                'doc_id': doc_id,
                'filename': filename,
                'chunks_count': len(chunks),
                'message': 'File uploaded and processed successfully'
            })
        
        return jsonify({'error': 'Invalid file type'}), 400
    
    except Exception as e:
        print(f"Upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@main_bp.route('/ask', methods=['POST'])
def ask_question():
    """Ask questions about uploaded documents"""
    try:
        data = request.get_json()
        question = data.get('question')
        
        if not question:
            return jsonify({'error': 'No question provided'}), 400
        
        # Retrieve relevant chunks
        vector_search = VectorSearch()
        relevant_chunks = vector_search.search(question, top_k=5)
        
        if not relevant_chunks:
            return jsonify({'error': 'No relevant documents found'}), 404
        
        # Generate answer using RAG
        rag_engine = RAGEngine()
        answer = rag_engine.generate_answer(question, relevant_chunks)
        
        # Generate citations
        citation_gen = CitationGenerator()
        citations = citation_gen.generate_citations(relevant_chunks)
        
        return jsonify({
            'answer': answer,
            'citations': citations,
            'sources': relevant_chunks
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/documents', methods=['GET'])
def list_documents():
    """List all uploaded documents"""
    try:
        metadata_folder = current_app.config['METADATA_FOLDER']
        documents = []
        
        for filename in os.listdir(metadata_folder):
            if filename.endswith('.json'):
                with open(os.path.join(metadata_folder, filename), 'r') as f:
                    doc_data = json.load(f)
                    documents.append(doc_data)
        
        return jsonify({'documents': documents})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/related/<doc_id>', methods=['GET'])
def find_related_papers(doc_id):
    """Find related papers using cosine similarity"""
    try:
        vector_search = VectorSearch()
        related_papers = vector_search.find_related_papers(doc_id, top_k=5)
        
        return jsonify({'related_papers': related_papers})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/delete/<doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    """Delete a document and its associated data"""
    try:
        # Remove from vector search index
        vector_search = VectorSearch()
        vector_search.remove_document(doc_id)
        
        # Delete the uploaded file
        upload_folder = current_app.config['UPLOAD_FOLDER']
        metadata_folder = current_app.config['METADATA_FOLDER']
        
        # Find and delete the uploaded file
        for filename in os.listdir(upload_folder):
            if filename.startswith(doc_id):
                file_path = os.path.join(upload_folder, filename)
                os.remove(file_path)
                print(f"Deleted uploaded file: {file_path}")
        
        # Delete metadata file
        metadata_file = os.path.join(metadata_folder, f"{doc_id}.json")
        if os.path.exists(metadata_file):
            os.remove(metadata_file)
            print(f"Deleted metadata file: {metadata_file}")
        
        return jsonify({
            'success': True,
            'message': f'Document {doc_id} deleted successfully'
        })
    
    except Exception as e:
        print(f"Error deleting document {doc_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@main_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'AI Research Assistant is running'})

@main_bp.route('/')
def index():
    """Serve the main application"""
    return send_from_directory('../frontend', 'index.html')

@main_bp.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS)"""
    return send_from_directory('../frontend', filename)

@main_bp.route('/debug')
def debug_page():
    """Serve the debug page"""
    return send_from_directory('..', 'debug_upload.html')

@main_bp.route('/debug-button')
def debug_button_page():
    """Serve the button debug page"""
    return send_from_directory('..', 'frontend/debug.html')

@main_bp.route('/simple-test')
def simple_test_page():
    """Serve the simple file input test page"""
    return send_from_directory('..', 'frontend/simple_test.html')

@main_bp.route('/test-upload-delete')
def test_upload_delete_page():
    """Serve the upload and delete test page"""
    return send_from_directory('..', 'test_upload_delete.html') 