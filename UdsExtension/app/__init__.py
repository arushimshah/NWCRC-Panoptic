import os
from flask import Flask
from flask_bootstrap import Bootstrap5

# Initialize extensions
bootstrap = Bootstrap5()

def create_app(config_name=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Load configuration
    from app.config import config
    config_name = config_name or os.getenv('FLASK_ENV', 'default')
    app.config.from_object(config[config_name])
    
    # Import db from models and initialize it with app
    from app.models.models import db
    db.init_app(app)
    
    # Initialize bootstrap
    bootstrap.init_app(app)
    
    # Register blueprints - using minimal versions first
    from app.routes.test_entry import test_entry_bp
    from app.routes.patient_match import patient_match_bp
    from app.routes.reporting import reporting_bp
    
    app.register_blueprint(test_entry_bp)
    app.register_blueprint(patient_match_bp)
    app.register_blueprint(reporting_bp)
    
    # Initialize database connections
    from app.db.database import init_db_connection, register_db_teardown
    with app.app_context():
        init_db_connection(app)
        register_db_teardown(app)
        
        # Update SQLAlchemy database URI to use the same URL as our engine
        app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLITE_ENGINE_URL']
    
    # Create SQLite database tables
    with app.app_context():
        # Import models here to avoid circular imports
        from app.models.models import UnmatchedTest, MultipleMatchTest, TestLog
        
        # Check if tables exist before creating them
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        existing_tables = inspector.get_table_names()
        
        app.logger.info(f"Database URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
        app.logger.info(f"Existing tables: {existing_tables}")
        
        # Force create all tables
        app.logger.info("Creating database tables...")
        # Use the db instance directly
        db.create_all()
        
        # Verify tables were created
        inspector = inspect(db.engine)
        tables_after_create = inspector.get_table_names()
        app.logger.info(f"Tables after create_all: {tables_after_create}")
    
    return app
