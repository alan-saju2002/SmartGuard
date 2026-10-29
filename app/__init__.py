import os
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "threads;1"

from flask import Flask

from flask_sqlalchemy import SQLAlchemy

from flask_login import LoginManager

from flask_bcrypt import Bcrypt


db = SQLAlchemy()

bcrypt = Bcrypt()

login_manager = LoginManager()


login_manager.login_view = "main.login"

login_manager.login_message = (
    "Please login to continue."
)

login_manager.login_message_category = "warning"


from .models import User, Contact, Alert


@login_manager.user_loader
def load_user(user_id):

    return User.query.get(
        int(user_id)
    )


def create_app():

    app = Flask(__name__)


    app.config["SECRET_KEY"] = (
        "smartguard_secret_key"
    )


    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///smartguard.db"
    )


    app.config[
        "SQLALCHEMY_TRACK_MODIFICATIONS"
    ] = False


    app.config[
        "UPLOAD_FOLDER"
    ] = "captured_images"


    db.init_app(app)

    bcrypt.init_app(app)

    login_manager.init_app(app)


    from .routes.main import main

    app.register_blueprint(main)


    with app.app_context():

        db.create_all()


    return app