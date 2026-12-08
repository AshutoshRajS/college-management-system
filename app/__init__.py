from flask import Flask

from app.routes import register_blueprints
from app.error_handlers import register_error_handlers


def create_app(test_config=None):
    """Create and configure the Flask application."""

    app = Flask(__name__)

    app.config.from_mapping(
        TESTING=False,
    )

    if test_config is not None:
        app.config.update(test_config)

    register_blueprints(app)

    register_error_handlers(app)

    return app