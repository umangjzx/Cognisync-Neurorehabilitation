import os
import logging
import secrets
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.INFO)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
_secret = os.environ.get("SESSION_SECRET") or os.environ.get("SECRET_KEY")
if not _secret:
    # Never fall back to a key that is public in the source: that would let anyone forge sessions.
    _secret = secrets.token_hex(32)
    logging.warning("SECRET_KEY is not set: using a random key, so sessions reset on every restart. "
                    "Set SECRET_KEY in the environment for production.")
app.secret_key = _secret
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("COOKIE_SECURE", "0") == "1"
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///neurobeat.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the app with the extension
db.init_app(app)

from security import init_security  # noqa: E402
throttle = init_security(app)

with app.app_context():
    # Import models to ensure tables are created
    import models  # noqa: F401
    db.create_all()
    logging.info("Database tables created successfully")

# Register the routes here too, so `flask run` (which loads app.py) serves the whole site.
import routes  # noqa: E402,F401
