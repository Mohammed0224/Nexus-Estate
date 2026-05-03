import uuid
import secrets
from datetime import datetime, timedelta, timezone
from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from models import db, User, PasswordResetToken
from routes import auth_bp

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter((User.username == data['username']) | (User.email == data['email'])).first():
        return jsonify({"msg": "Username or email already exists"}), 409
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        role='admin' if User.query.count() == 0 else 'user'
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({"msg": "User created successfully", "user_id": str(user.id)}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({"msg": "Invalid credentials"}), 401
    
    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    refresh_token = create_refresh_token(identity=str(user.id))
    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {"id": str(user.id), "username": user.username, "email": user.email, "role": user.role}
    })

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    user = User.query.get(identity)
    if not user: return jsonify({"msg": "User not found"}), 404
    new_access = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": new_access})

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user: return jsonify({"msg": "Email not found"}), 404
    
    token = secrets.token_urlsafe(32)
    reset = PasswordResetToken(user_id=user.id, token=token, expires_at=datetime.now(timezone.utc) + timedelta(hours=1))
    db.session.add(reset)
    db.session.commit()
    
    # In production: send email with reset link
    print(f"[DEV] Password reset token for {user.email}: {token}")
    return jsonify({"msg": "Reset token sent to email (check console)"})

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    reset = PasswordResetToken.query.filter_by(token=data['token']).first()
    if not reset or reset.used or reset.expires_at < datetime.now(timezone.utc):
        return jsonify({"msg": "Invalid or expired token"}), 400
    
    user = User.query.get(reset.user_id)
    user.password_hash = generate_password_hash(data['new_password'])
    reset.used = True
    db.session.commit()
    return jsonify({"msg": "Password updated successfully"})

@auth_bp.route('/profile', methods=['GET', 'PUT'])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if request.method == 'PUT':
        data = request.get_json()
        for field in ['username', 'bio', 'profile_picture_url']:
            if field in data: setattr(user, field, data[field])
        db.session.commit()
    return jsonify({f: getattr(user, f) for f in ['id', 'username', 'email', 'role', 'bio', 'profile_picture_url']})