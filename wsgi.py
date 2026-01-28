"""
WSGI entry point for gunicorn
This file imports the Flask app from app.py to avoid naming conflicts
with the app/ package directory.
"""
import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(__file__))

# Import the Flask app from app.py
# We need to import it this way because there's a naming conflict
# between app.py and the app/ directory
import importlib.util
spec = importlib.util.spec_from_file_location("application", "server.py")
application_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(application_module)

# Export the Flask app
app = application_module.app
