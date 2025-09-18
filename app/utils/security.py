# app/utils/security.py
import re
from flask_mail import Mail, Message
from flask import current_app

mail = Mail()

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    return True, "Password is valid"

def send_reset_email(user_email, reset_token):
    """Send password reset email"""
    msg = Message(
        'Password Reset Request',
        recipients=[user_email]
    )
    reset_url = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/reset-password?token={reset_token}"

    msg.body = f'''
To reset your password, visit the following link:
{reset_url}

If you did not make this request, simply ignore this email and no changes will be made.
This link will expire in 1 hour.

Best regards,
Go game Team    '''

    msg.html = f'''
<html>
<body>
    <h2>Password Reset Request</h2>
    <p>To reset your password, click the button below:</p>
    <p><a href="{reset_url}" style="background-color: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Reset Password</a></p>
    <p>Or copy and paste this link in your browser:</p>
    <p>{reset_url}</p>
    <p><strong>This link will expire in 1 hour.</strong></p>
    <p>If you did not make this request, simply ignore this email and no changes will be made.</p>
    <hr>
    <p>Best regards,<br>Your App Team</p>
</body>
</html>
    '''

    sent = False
    max_attempts = 1
    attempt = 0

    while attempt < max_attempts and not sent:
        if mail:
            if hasattr(mail, 'send') and callable(mail.send):
                mail.send(msg)
                sent = True
            else:
                print("Error: Mail send method not available")
                return False
        else:
            print("Error: Mail service not configured")
            return False
        attempt += 1

    if not sent:
        print("Error: Failed to send email")
        return False

    return True