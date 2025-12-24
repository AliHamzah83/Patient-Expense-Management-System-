import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify, request
from flask_cors import CORS
from src.models.database import create_tables
from src.routes.patient import patient_bp
from src.routes.expense import expense_bp
from src.routes.export import export_bp

app = Flask(__name__)
app.static_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app.static_url_path = '/static'
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Enable CORS for all routes
CORS(app)

# Register blueprints with correct URL prefix
app.register_blueprint(patient_bp, url_prefix='/api')
app.register_blueprint(expense_bp, url_prefix='/api')
app.register_blueprint(export_bp, url_prefix='/api')

# Initialize database
create_tables()

# Serve index.html for the root URL
@app.route('/')
def index():
    try:
        return send_from_directory(app.static_folder, 'index.html')
    except Exception as e:
        print(f"Error serving index.html: {str(e)}")
        return "Error: Could not load application", 500

# Serve static files
@app.route('/<path:filename>')
def serve_static(filename):
    try:
        return send_from_directory(app.static_folder, filename)
    except Exception as e:
        print(f"Error serving static file {filename}: {str(e)}")
        return f"Error: File {filename} not found", 404

# Debug route to check static folder path
@app.route('/debug/static-path')
def debug_static_path():
    return {
        'static_folder': app.static_folder,
        'static_url_path': app.static_url_path,
        'exists': os.path.exists(app.static_folder),
        'files': os.listdir(app.static_folder) if os.path.exists(app.static_folder) else []
    }


# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'الصفحة غير موجودة'}), 404
    return send_from_directory(app.static_folder, 'index.html')

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'خطأ في الخادم'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
