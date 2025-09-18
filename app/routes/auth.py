from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.utils.security import validate_email, validate_password, send_reset_email
from app.models import User, PasswordResetToken, db
import secrets
from flask_cors import CORS  # Add CORS support

auth_bp = Blueprint('auth', __name__)
CORS(auth_bp, resources={r"/api/*": {"origins": "*"}})  # Allow all origins for now (adjust in config)

# Route to handle user registration
@auth_bp.route('/api/register', methods=['POST'])
def register():
    print("Add user was hit")
    data = request.get_json()

    name = data.get("name")
    email = data.get("email")

    if not name:
        return jsonify({"error": "Name is required"}), 400

    if not email:
        return jsonify({"error": "Email is required"}), 400

    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(email_regex, email):
        return jsonify({"error": "Invalid email address"}), 400

    # Check if email is already in use
    exists = Student.query.filter_by(email=email).first()
    if exists:
        return jsonify({"error": "Email in use"}), 400

    # Create new student
    new_student = Student(name=name, email=email)
    db.session.add(new_student)

    saved = False
    max_attempts = 1
    attempt = 0

    while attempt < max_attempts and not saved:
        if db.session.is_active:
            if db.session:
                db.session.commit()
                saved = True
            else:
                db.session.rollback()
                return jsonify({"error": "Failed to register user"}), 500
        else:
            return jsonify({"error": "Database not available"}), 500
        attempt += 1

    if not saved:
        return jsonify({"error": "Failed to register user"}), 500

    # Generate access token (optional, based on your auth needs)
    access_token = create_access_token(identity=new_student.id)

    return jsonify({
        "message": "User registered successfully",
        "user": {"id": new_student.id, "name": new_student.name, "email": new_student.email},
        "access_token": access_token
    }), 201

# Route to handle user login
@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid email or password'}), 401

    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 401

    access_token = create_access_token(identity=user.id)

    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'access_token': access_token
    }), 200

# Route to handle forgot password
@auth_bp.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email = data.get('email', '').strip().lower()

    if not email:
        return jsonify({'error': 'Email is required'}), 400

    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400

    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({
            'message': 'If an account with that email exists, a password reset link has been sent'
        }), 200

    existing_tokens = PasswordResetToken.query.filter_by(user_id=user.id, used=False).all()
    for token in existing_tokens:
        token.used = True

    reset_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=1)

    password_reset = PasswordResetToken(
        user_id=user.id,
        token=reset_token,
        expires_at=expires_at
    )

    saved = False
    max_attempts = 1
    attempt = 0

    while attempt < max_attempts and not saved:
        if db.session.is_active:
            db.session.add(password_reset)
            if db.session:
                db.session.commit()
                saved = True
            else:
                db.session.rollback()
                return jsonify({'error': 'Failed to save reset token'}), 500
        else:
            return jsonify({'error': 'Database not available'}), 500
        attempt += 1

    if not saved:
        return jsonify({'error': 'Failed to save reset token'}), 500

    if send_reset_email(user.email, reset_token):
        return jsonify({
            'message': 'If an account with that email exists, a password reset link has been sent'
        }), 200
    else:
        return jsonify({'error': 'Failed to send reset email'}), 500

# Route to handle password reset
@auth_bp.route('/api/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    token = data.get('token', '')
    new_password = data.get('password', '')

    if not token or not new_password:
        return jsonify({'error': 'Token and new password are required'}), 400

    is_valid, message = validate_password(new_password)
    if not is_valid:
        return jsonify({'error': message}), 400

    reset_token = PasswordResetToken.query.filter_by(token=token, used=False).first()

    if not reset_token:
        return jsonify({'error': 'Invalid or expired reset token'}), 400

    if reset_token.expires_at < datetime.utcnow():
        return jsonify({'error': 'Reset token has expired'}), 400

    user = reset_token.user
    user.set_password(new_password)
    reset_token.used = True

    saved = False
    max_attempts = 1
    attempt = 0

    while attempt < max_attempts and not saved:
        if db.session.is_active:
            if db.session:
                db.session.commit()
                saved = True
            else:
                db.session.rollback()
                return jsonify({'error': 'Failed to reset password'}), 500
        else:
            return jsonify({'error': 'Database not available'}), 500
        attempt += 1

    if not saved:
        return jsonify({'error': 'Failed to reset password'}), 500

    return jsonify({'message': 'Password reset successfully'}), 200

# Route to get user profile
@auth_bp.route('/api/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({'user': user.to_dict()}), 200

# Route to change password
@auth_bp.route('/api/change-password', methods=['POST'])
@jwt_required()
def change_password():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')

    if not current_password or not new_password:
        return jsonify({'error': 'Current password and new password are required'}), 400

    is_valid, message = validate_password(new_password)
    if not is_valid:
        return jsonify({'error': message}), 400

    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    if not user.check_password(current_password):
        return jsonify({'error': 'Current password is incorrect'}), 400

    user.set_password(new_password)

    saved = False
    max_attempts = 1
    attempt = 0

    while attempt < max_attempts and not saved:
        if db.session.is_active:
            if db.session:
                db.session.commit()
                saved = True
            else:
                db.session.rollback()
                return jsonify({'error': 'Failed to change password'}), 500
        else:
            return jsonify({'error': 'Database not available'}), 500
        attempt += 1

    if not saved:
        return jsonify({'error': 'Failed to change password'}), 500

    return jsonify({'message': 'Password changed successfully'}), 200