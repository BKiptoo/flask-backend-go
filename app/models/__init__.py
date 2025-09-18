from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .player import User
from .password_reset_token import PasswordResetToken