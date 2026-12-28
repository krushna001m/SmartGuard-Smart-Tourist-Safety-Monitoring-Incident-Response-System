import os

class Config:
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'smart-tourist-secret-key-123'
    
    # --- FIX: Tell Flask where templates are ---
    # os.path.abspath gets the full path to the 'frontend/templates' folder
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../frontend/templates'))
    
    # Database path (SQLite)
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, '../data/tourist_db.sqlite')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # API Keys
    WEATHER_API_KEY = "your_weather_api_key_here"
    
    # Blockchain Settings
    BLOCKCHAIN_NODE_URL = "http://127.0.0.1:7545"
    CONTRACT_ADDRESS = "0x123..."
    WALLET_PRIVATE_KEY = "0xabc..."