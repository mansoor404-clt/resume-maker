"""
WSGI entry point for production deployment
Use this with Gunicorn or other WSGI servers
"""

import os
import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Load environment variables
from dotenv import load_dotenv
env_file = project_root / '.env'
if env_file.exists():
    load_dotenv(env_file)

# Import Flask app
from app import app, init_db, train_ml_model

# Initialize on startup
if __name__ != '__main__':
    # Initialize database
    init_db()
    
    # Train ML models
    train_ml_model()

if __name__ == '__main__':
    # For development
    init_db()
    train_ml_model()
    app.run(debug=True, host='0.0.0.0', port=5000)
