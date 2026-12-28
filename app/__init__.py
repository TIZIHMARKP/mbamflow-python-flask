
from flask import Flask, jsonify
from flask_cors import CORS

from app.config import config_by_name
from app.extensions import db, migrate, jwt, limiter
from app.utils.token_blocklist import is_token_revoked

from app.routes.auth_routes import auth_bp
from app.routes.account_routes import accounts_bp
from app.routes.transfer_routes import transfers_bp
from app.routes.conversion_routes import convert_bp
from app.routes.card_routes import card_bp
from app.routes.transaction_routes import transactions_bp

def create_app(env_name: str='development') -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name[env_name])

    CORS(app, origins = app.config['FRONTEND_URLS'], supports_credentials = False)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        return is_token_revoked(jwt_payload['jti'])

    @app.errorhandler(429)
    def ratelimit_handler(e):
        return jsonify({
            "error": "rate_limit_exceeded",
            "message": "Too many requests, Please try again later"
        }), 429

    # blueprints reg
    from app.routes.health_routes import health_bp
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(accounts_bp)
    app.register_blueprint(transfers_bp)
    app.register_blueprint(convert_bp)
    app.register_blueprint(card_bp)
    app.register_blueprint(transactions_bp)

    from app import models

    return app
