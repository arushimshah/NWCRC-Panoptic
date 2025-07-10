import pyodbc
from flask import current_app, g
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def get_pm360_connection():
    """
    Get a connection to the PM360Db database.
    Connection is stored in the application context g object for reuse.
    """
    if 'pm360_conn' not in g:
        try:
            g.pm360_conn = pyodbc.connect(current_app.config['PM360_CONNECTION_STRING'])
        except pyodbc.Error as e:
            current_app.logger.error(f"Failed to connect to PM360Db: {e}")
            raise
    
    return g.pm360_conn

def get_pm360_cursor():
    """Get a cursor for executing SQL queries on PM360Db."""
    conn = get_pm360_connection()
    return conn.cursor()

def close_pm360_connection(e=None):
    """Close the PM360Db connection if it exists."""
    conn = g.pop('pm360_conn', None)
    
    if conn is not None:
        conn.close()

def init_db_connection(app):
    """
    Initialize database connections and register teardown handlers.
    This should be called when setting up the application.
    """
    # Register close_pm360_connection to be called when the application context ends
    app.teardown_appcontext(close_pm360_connection)
    
    # Create SQLAlchemy engine and session for the local SQLite database
    # Use a file path instead of a URL to ensure we're connecting to the right file
    db_path = 'instance/temp_storage.db'
    app.logger.info(f"Initializing SQLite connection with path: {db_path}")
    
    # Create the engine with an absolute path
    import os
    absolute_path = os.path.join(os.path.dirname(app.instance_path), db_path)
    app.logger.info(f"Absolute path to database: {absolute_path}")
    
    # Create the engine with the sqlite:/// prefix
    engine_url = f"sqlite:///{absolute_path}"
    app.logger.info(f"Engine URL: {engine_url}")
    
    engine = create_engine(engine_url)
    app.session_factory = sessionmaker(bind=engine)
    
    # Store the engine URL in the app config for consistent use
    app.config['SQLITE_ENGINE_URL'] = engine_url
    
    # Test the connection
    try:
        connection = engine.connect()
        app.logger.info("Successfully connected to SQLite database")
        connection.close()
    except Exception as e:
        app.logger.error(f"Failed to connect to SQLite database: {e}")

def get_sqlite_session():
    """Get a session for the local SQLite database."""
    if 'sqlite_session' not in g:
        current_app.logger.info(f"Creating new SQLite session with URL: {current_app.config['SQLITE_ENGINE_URL']}")
        g.sqlite_session = current_app.session_factory()
        
        # Test the session by querying the tables
        try:
            from sqlalchemy import inspect
            inspector = inspect(g.sqlite_session.bind)
            tables = inspector.get_table_names()
            current_app.logger.info(f"Tables accessible in this session: {tables}")
        except Exception as e:
            current_app.logger.error(f"Error inspecting tables in session: {e}")
    
    return g.sqlite_session

def close_sqlite_session(e=None):
    """Close the SQLite session if it exists."""
    session = g.pop('sqlite_session', None)
    
    if session is not None:
        session.close()

# Register this to be called when the application context ends
def register_db_teardown(app):
    app.teardown_appcontext(close_sqlite_session)
