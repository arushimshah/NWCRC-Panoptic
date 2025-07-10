import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration."""
    # Secret key for form CSRF protection
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-for-development-only')
    
    # Database configurations
    PM360_CONNECTION_STRING = os.getenv(
        'PM360_CONNECTION_STRING', 
        'DRIVER={SQL Server};SERVER=NWCRC-SQL;DATABASE=PM360Db;UID=PM360User;PWD=ilove1980#;'
    )
    
    # SQLite for temporary storage - path for file database
    # Use absolute path to ensure the correct file is used
    SQLITE_DB_PATH = os.getenv('SQLITE_DB_PATH', 'sqlite:///temp_storage.db')
    
    # Required by Flask-SQLAlchemy
    SQLALCHEMY_DATABASE_URI = SQLITE_DB_PATH
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Default substances for UDS test
    DEFAULT_SUBSTANCES = [
        'MET', 'MOP', 'MTD', 'OXY', 'PCP', 'THC', 
        'AMP', 'BAR', 'BUP', 'BZO', 'COC', 'MDMA'
    ]
    
    # Application settings
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    

class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    DEBUG = True
    # Use in-memory SQLite for testing
    SQLITE_DB_PATH = 'sqlite:///:memory:'
    SQLALCHEMY_DATABASE_URI = SQLITE_DB_PATH
    

class ProductionConfig(Config):
    """Production configuration."""
    # Ensure all required environment variables are set in production
    def __init__(self):
        if not os.getenv('SECRET_KEY'):
            raise ValueError("SECRET_KEY environment variable must be set in production")
        if not os.getenv('PM360_CONNECTION_STRING'):
            raise ValueError("PM360_CONNECTION_STRING environment variable must be set in production")


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
