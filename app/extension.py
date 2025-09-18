from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager

# Create uninitialized instances (not bound to an app yet)
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()