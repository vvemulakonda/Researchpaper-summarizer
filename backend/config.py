import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration class for the AI Research Assistant"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    
    # File upload settings
    UPLOAD_FOLDER = 'data/uploads'
    EMBEDDINGS_FOLDER = 'data/embeddings'
    METADATA_FOLDER = 'data/metadata'
    ALLOWED_EXTENSIONS = {'pdf'}
    
    # OpenAI settings (direct OpenAI)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = 'gpt-4'
    OPENAI_EMBEDDING_MODEL = 'text-embedding-ada-002'
    
    # Azure OpenAI settings
    AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT')
    AZURE_OPENAI_API_KEY = os.getenv('AZURE_OPENAI_API_KEY')
    AZURE_OPENAI_API_VERSION = '2024-12-01-preview'
    
    # Model selection
    def get_model_name(self):
        """Get the appropriate model name based on configuration"""
        if self.AZURE_OPENAI_ENDPOINT and self.AZURE_OPENAI_API_KEY:
            # For Azure, you might need to use deployment names
            return os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME', 'gpt-4')
        else:
            return self.OPENAI_MODEL
    
    def get_embedding_model_name(self):
        """Get the appropriate embedding model name"""
        if self.AZURE_OPENAI_ENDPOINT and self.AZURE_OPENAI_API_KEY:
            # For Azure, you might need to use deployment names
            return os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME', 'text-embedding-ada-002')
        else:
            return self.OPENAI_EMBEDDING_MODEL
    
    # FAISS settings
    FAISS_INDEX_PATH = 'data/embeddings/faiss_index'
    FAISS_METADATA_PATH = 'data/embeddings/metadata.pkl'
    
    # RAG settings
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    TOP_K_RESULTS = 5
    
    # Citation settings
    DEFAULT_CITATION_STYLE = 'APA'
    
    @staticmethod
    def init_app(app):
        """Initialize application with configuration"""
        # Ensure directories exist
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.EMBEDDINGS_FOLDER, exist_ok=True)
        os.makedirs(Config.METADATA_FOLDER, exist_ok=True) 