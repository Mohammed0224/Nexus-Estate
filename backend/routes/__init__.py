from flask import Blueprint
auth_bp = Blueprint('auth', __name__)
properties_bp = Blueprint('properties', __name__)
comments_bp = Blueprint('comments', __name__)

from routes import auth, properties, comments