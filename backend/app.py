import os
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from config import Config
# Import db from models, NOT create it here
from models import db 

def create_app():
    # Serve frontend static files
    app = Flask(__name__, static_folder='../frontend', static_url_path='')
    app.config.from_object(Config)
    
    # Enable CORS for frontend
    CORS(app, supports_credentials=True)
    
    # Initialize DB with the app
    db.init_app(app)
    
    jwt = JWTManager(app)
    migrate = Migrate(app, db)

    # Register API Blueprints
    from routes import auth_bp, properties_bp, comments_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(properties_bp, url_prefix='/api/properties')
    app.register_blueprint(comments_bp, url_prefix='/api/comments')

    # Serve uploaded images
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # Create tables if they don't exist
    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == '__main__':
    # Run on localhost:5000
    app.run(debug=True, port=5000)