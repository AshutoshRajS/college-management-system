from flask import Flask


def create_app(test_config=None):
    """Create and configure the Flask application."""

    app = Flask(__name__)

    app.config.from_mapping(
        TESTING=False,
    )

    if test_config is not None:
        app.config.update(test_config)

    return app