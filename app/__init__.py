
from flask import Flask, jsonify
from app.config import config_by_name
from app.extensions import db, migrate, jwt


def create_app(env_name: str='development') -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name[env_name])

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # blueprints reg
    from app.routes.health_routes import health_bp
    app.register_blueprint(health_bp)

    from app.models.user import User
    from app.models.account import Account
    from app.models.card import Card
    from app.models.transaction import Transaction

    return app
