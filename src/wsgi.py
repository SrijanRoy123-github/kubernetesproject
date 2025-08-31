# src/wsgi.py
from .app import create_app

# Create the Flask application object
app = create_app()
