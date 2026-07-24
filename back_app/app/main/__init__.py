import logging
import os

from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from .config import config_by_name


logging.basicConfig(format='%(name)s - %(lineno)d - %(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)
log = logging.getLogger(__name__)

config_name = os.getenv('FLASK_SERVER_ENV') or 'dev'
db = SQLAlchemy()

app = Flask(__name__)
app.config.from_object(config_by_name[config_name])
db.init_app(app)

migrate = Migrate()
migrate.init_app(app, db)

CORS(app, supports_credentials=True)

# Flask-Login setup
from flask_login import LoginManager
from app.main.user_operations.user import User

login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.before_request
def before_request():
    """Remove any existing DB sessions before each request."""
    db.session.remove()
