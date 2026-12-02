from flask import render_template, request

from . import app


@app.route("/")
def main():
    return render_template("resume.html", title="Резюме")


@app.route("/resume")
def resume():
    return render_template("resume.html", title="Резюме")


@app.route("/contacts", methods=["GET", "POST"])
def contacts():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        return render_template(
            "contacts.html",
            title="Контакти",
            message=f"Дякуємо, {name or 'друже'}! Це демонстраційна форма — повідомлення не надсилалося.",
        )
    return render_template("contacts.html", title="Контакти")


@app.route("/homepage")
def home():
    agent = request.user_agent.string
    return render_template("homepage.html", title="Головна сторінка", agent=agent)
