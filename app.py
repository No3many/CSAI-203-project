from flask import Flask, render_template
from config import SECRET_KEY
from database.db import initialize_database
from controllers.auth_controller import auth_bp
from controllers.admin_controller import admin_bp
from controllers.task_controller import task_bp
from controllers.task_write_controller import task_write_bp
from controllers.organization_controller import organization_bp
from controllers.profile_controller import profile_bp


def create_app():
    initialize_database()
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="views/static",
    )
    app.config["SECRET_KEY"] = SECRET_KEY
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
    application = create_app()
    application.run(debug=True)
