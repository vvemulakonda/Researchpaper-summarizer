from flask import Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, origins=['*'], methods=['GET', 'POST', 'DELETE', 'OPTIONS'], allow_headers=['Content-Type'])
    
    # Configuration
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
    app.config['UPLOAD_FOLDER'] = 'data/uploads'
    app.config['EMBEDDINGS_FOLDER'] = 'data/embeddings'
    app.config['METADATA_FOLDER'] = 'data/metadata'
    
    # Ensure directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['EMBEDDINGS_FOLDER'], exist_ok=True)
    os.makedirs(app.config['METADATA_FOLDER'], exist_ok=True)
    
    # Register blueprints
    try:
        from backend.routes import main_bp
    except ImportError:
        from routes import main_bp
    app.register_blueprint(main_bp)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5001) 