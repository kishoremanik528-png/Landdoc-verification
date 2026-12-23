import logging

from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from database.database import init_db
from routes import register_routes


def create_app():
    Config.validate()
    app = Flask(__name__)
    app.config.from_object(Config)

    app.logger.setLevel(logging.INFO)

    # Only the configured frontend origins may call the API.
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    @app.errorhandler(413)
    def request_entity_too_large(_error):
        return jsonify({"success": False, "message": "Uploaded file exceeds the size limit."}), 413

    @app.errorhandler(500)
    def internal_server_error(_error):
        app.logger.exception("Unhandled backend error")
        return jsonify({"success": False, "message": "An internal server error occurred."}), 500

    # Initialize SQLAlchemy Database
    init_db(app)

    # Register API Blueprints
    register_routes(app)

    @app.route('/', methods=['GET'])
    def health_check():
        return jsonify({
            "service": "LANDGUARD AI Backend",
            "status": "ONLINE",
            "version": "1.0.0",
            "disclaimer": "AI recommendations are for verification assistance only. Final decisions remain with authorized human officers."
        })

    return app


app = create_app()


if __name__ == '__main__':
    port = int(__import__("os").environ.get("PORT", "5000"))
    print(f"[START] LANDGUARD AI Flask Backend listening on port {port}")
    app.run(host='0.0.0.0', port=port, debug=not Config.IS_PRODUCTION)
