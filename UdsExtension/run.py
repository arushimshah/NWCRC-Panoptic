import os
from app import create_app
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Create application instance
app = create_app(os.getenv('FLASK_ENV', 'development'))

@app.route('/')
def index():
    """Root route that redirects to the test entry page."""
    from flask import redirect, url_for
    return redirect(url_for('test_entry.test_entry_page'))

if __name__ == '__main__':
    # Run the application
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)