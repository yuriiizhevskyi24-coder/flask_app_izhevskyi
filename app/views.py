import logging
from pathlib import Path
from flask import Blueprint, render_template, request, flash, redirect, url_for
from .forms import ContactForm
from .posts.models import Post
from .extensions import db

main_bp = Blueprint("main", __name__)

log_path = Path(__file__).resolve().parent.parent / "logs"
log_path.mkdir(exist_ok=True)
logging.basicConfig(
    filename=log_path / "contacts.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


@main_bp.route("/")
def main():
    posts = db.session.scalars(db.select(Post).where(Post.is_active.is_(True)).order_by(Post.posted.desc())).all()
    return render_template("resume.html", title="Резюме", posts=posts)


@main_bp.route("/resume")
def resume():
    posts = db.session.scalars(db.select(Post).where(Post.is_active.is_(True)).order_by(Post.posted.desc())).all()
    return render_template("resume.html", title="Резюме", posts=posts)


@main_bp.route("/contacts", methods=["GET", "POST"])
def contacts():
    form = ContactForm()
    if form.validate_on_submit():
        try:
            logging.info(
                "Contact form: name=%s email=%s phone=%s subject=%s message=%s",
                form.name.data, form.email.data, form.phone.data,
                form.subject.data, form.message.data,
            )
            flash("Ваше повідомлення успішно збережено.", "success")
        except Exception:
            logging.exception("Не вдалося записати контактне повідомлення")
            flash("Не вдалося зберегти повідомлення. Спробуйте ще раз.", "danger")
        return redirect(url_for("main.contacts"))
    if request.method == "POST":
        flash("Перевірте правильність заповнення форми.", "danger")
    return render_template("contacts.html", title="Контакти", form=form)


@main_bp.route("/homepage")
def home():
    agent = request.user_agent.string
    return render_template("homepage.html", title="Головна сторінка", agent=agent)
