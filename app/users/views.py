from datetime import timedelta

from flask import (
    current_app,
    flash,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from . import user_bp


DEMO_USERNAME = "admin"
DEMO_PASSWORD = "12345"


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name = name.upper()
    age = request.args.get("age", None, int)
    return render_template("users/hi.html", name=name, age=age, title="Привітання")


@user_bp.route("/admin")
def admin():
    target_url = url_for("users.greetings", name="administrator", age=45, _external=False)
    return redirect(target_url)


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == DEMO_USERNAME and password == DEMO_PASSWORD:
            session["username"] = username
            flash("Ви успішно увійшли в систему.", "success")
            return redirect(url_for("users.profile"))
        flash("Неправильне ім’я користувача або пароль.", "danger")
        return redirect(url_for("users.login"))
    return render_template("users/login.html", title="Вхід")


@user_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if "username" not in session:
        flash("Спочатку увійдіть у систему.", "warning")
        return redirect(url_for("users.login"))

    if request.method == "POST":
        action = request.form.get("action")
        if action == "add_cookie":
            key = request.form.get("cookie_key", "").strip()
            value = request.form.get("cookie_value", "")
            max_age_raw = request.form.get("max_age", "").strip()
            try:
                max_age = int(max_age_raw)
                if not key or max_age <= 0:
                    raise ValueError
            except ValueError:
                flash("Вкажіть ключ і додатний термін дії у секундах.", "danger")
            else:
                response = make_response(redirect(url_for("users.profile")))
                response.set_cookie(key, value, max_age=max_age, httponly=True, samesite="Lax")
                flash(f"Cookie «{key}» успішно додано.", "success")
                return response

        elif action == "delete_cookie":
            key = request.form.get("delete_key", "").strip()
            if not key:
                flash("Вкажіть ключ cookie для видалення.", "danger")
            elif key not in request.cookies:
                flash(f"Cookie «{key}» не знайдено.", "warning")
            else:
                response = make_response(redirect(url_for("users.profile")))
                response.delete_cookie(key)
                flash(f"Cookie «{key}» успішно видалено.", "success")
                return response

        elif action == "delete_all":
            response = make_response(redirect(url_for("users.profile")))
            session_cookie_name = current_app.config.get("SESSION_COOKIE_NAME", "session")
            for key in request.cookies:
                if key != session_cookie_name:
                    response.delete_cookie(key)
            flash("Усі користувацькі cookies видалено.", "success")
            return response

        return redirect(url_for("users.profile"))

    cookies = sorted(request.cookies.items())
    theme = request.cookies.get("profile_theme", "light")
    if theme not in ("light", "dark"):
        theme = "light"
    return render_template("users/profile.html", title="Профіль", username=session["username"], cookies=cookies, theme=theme)


@user_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    flash("Ви вийшли із системи.", "info")
    return redirect(url_for("users.login"))


@user_bp.route("/profile/theme/<theme>")
def set_profile_theme(theme):
    if "username" not in session:
        flash("Спочатку увійдіть у систему.", "warning")
        return redirect(url_for("users.login"))
    if theme not in ("light", "dark"):
        flash("Невідома кольорова схема.", "danger")
        return redirect(url_for("users.profile"))
    response = make_response(redirect(url_for("users.profile")))
    response.set_cookie("profile_theme", theme, max_age=60 * 60 * 24 * 30, httponly=True, samesite="Lax")
    flash("Кольорову схему змінено.", "success")
    return response
