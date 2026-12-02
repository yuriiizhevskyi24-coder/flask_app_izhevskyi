import logging
from pathlib import Path
from flask import render_template, request, flash, redirect, url_for
from . import app
from .forms import ContactForm

log_path = Path(app.root_path).parent / "logs"
log_path.mkdir(exist_ok=True)
logging.basicConfig(
    filename=log_path / "contacts.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


@app.route("/")
def main():
    return render_template("resume.html", title="Резюме")


@app.route("/resume")
def resume():
    return render_template("resume.html", title="Резюме")


@app.route("/contacts", methods=["GET", "POST"])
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
            app.logger.exception("Не вдалося записати контактне повідомлення")
            flash("Не вдалося зберегти повідомлення. Спробуйте ще раз.", "danger")
        return redirect(url_for("contacts"))
    if request.method == "POST":
        flash("Перевірте правильність заповнення форми.", "danger")
    return render_template("contacts.html", title="Контакти", form=form)


@app.route("/homepage")
def home():
    agent = request.user_agent.string
    return render_template("homepage.html", title="Головна сторінка", agent=agent)
