from flask import Flask, render_template
from flask_login import current_user
from .config import config_by_name
from .extensions import db, migrate, bcrypt, login_manager


def create_app(config_name=None):
    app = Flask(__name__)
    selected_config = config_name or "development"
    app.config.from_object(config_by_name.get(selected_config, config_by_name["development"]))

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    from .posts.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from . import views
    from .posts import models
    from .products import models as product_models
    from .posts import post_bp
    from .users import user_bp
    from .products import product_bp

    app.register_blueprint(views.main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(post_bp)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html", title="Сторінку не знайдено"), 404

    return app


app = create_app()
