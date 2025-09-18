from flask import Flask
from .config import Config
from .extension import db, migrate, jwt
from .models import *
from .routes.auth import auth_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api')

    with app.app_context():
        db.create_all()  # Create database tables

    return app