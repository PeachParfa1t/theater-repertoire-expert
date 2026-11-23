from flask import Flask

from .knowledge import load_rules


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
    app.config["RULES"] = load_rules()

    from .routes import main
    from .presentation import describe_condition, fact_text

    app.register_blueprint(main)
    app.jinja_env.globals.update(
        describe_condition=describe_condition,
        fact_text=fact_text,
    )
    return app
