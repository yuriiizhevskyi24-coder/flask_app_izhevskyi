from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "lab2-development-key"


@app.route("/")
@app.route("/resume")
def resume():
    return render_template("resume.html", title="Резюме")


@app.route("/contacts", methods=["GET", "POST"])
def contacts():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        flash(f"Дякуємо, {name or 'друже'}! Це демонстраційна форма — повідомлення не надсилалося.", "success")
        return redirect(url_for("contacts"))

    return render_template("contacts.html", title="Контакти")


if __name__ == "__main__":
    app.run(debug=True)
