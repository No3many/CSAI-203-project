
from flask import Flask, render_template
import database.db as database_module

from config import configurations
from database.db import initialize_database

from controllers.auth_controller import auth_bp
from controllers.admin_controller import admin_bp
from controllers.task_controller import task_bp
from controllers.task_write_controller import task_write_bp
from controllers.organization_controller import organization_bp
from controllers.profile_controller import profile_bp


def create_app(config_name="development", test_config=None):
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="views/static",
    )

    if config_name not in configurations:
        raise ValueError(
            f"Invalid configuration name: {config_name}"
        )

    app.config.from_object(configurations[config_name])

    if config_name == "development":
        app.config["DATABASE_PATH"] = database_module.DATABASE_PATH

    # Allow custom configuration overrides
    if test_config is not None:
        app.config.update(test_config)

    # Initialize the selected database
    initialize_database(app.config["DATABASE_PATH"])

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(task_write_bp)
    app.register_blueprint(organization_bp)
    app.register_blueprint(profile_bp)

    @app.route("/")
    def home():
        return render_template("home.html")

    return app


if __name__ == "__main__":
    application = create_app("development")
    application.run(
        debug=application.config["DEBUG"]
    )
