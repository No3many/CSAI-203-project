"""Flask application entry point."""
from flask import Flask, render_template
from config import SECRET_KEY
from controllers.auth_controller import auth_bp
from controllers.admin_controller import admin_bp
def create_app():
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="views/static",
    )
    app.config["SECRET_KEY"] = SECRET_KEY
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    

    @app.route("/")
    def home():
        return render_template("home.html")

    # Register feature blueprints here after their controllers are implemented.
    # Example:
    # from controllers.auth_controller import auth_bp
    # app.register_blueprint(auth_bp)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
