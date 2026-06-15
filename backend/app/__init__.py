from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()


def _register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({'error': 'Internal server error'}), 500


def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')

    db.init_app(app)
    CORS(app)
    _register_error_handlers(app)

    with app.app_context():
        from app.config import Config
        from app.db_init import ensure_database_exists
        from app.routes import users, keywords, histories, keywords_global, health, dev

        ensure_database_exists(Config.SQLALCHEMY_DATABASE_URI)

        app.register_blueprint(health.bp)
        app.register_blueprint(users.bp)
        app.register_blueprint(keywords.bp)
        app.register_blueprint(keywords_global.bp)
        app.register_blueprint(histories.bp)
        app.register_blueprint(dev.bp)

        db.create_all()

    return app
