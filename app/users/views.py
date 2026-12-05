from flask import current_app, flash, make_response, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user, login_required
from sqlalchemy import or_
from . import user_bp
from ..extensions import db, bcrypt
from ..posts.models import User


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name = name.upper()
    age = request.args.get("age", None, int)
    return render_template("users/hi.html", name=name, age=age, title="Привітання")


@user_bp.route("/admin")
def admin():
    target_url = url_for("users.greetings", name="administrator", age=45, _external=False)
    return redirect(target_url)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.profile"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        errors = []
        if len(username) < 3 or len(username) > 80:
            errors.append("Ім’я користувача має містити від 3 до 80 символів.")
        if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            errors.append("Введіть коректну email-адресу.")
        if len(password) < 8:
            errors.append("Пароль має містити щонайменше 8 символів.")
        if password != confirm:
            errors.append("Паролі не співпадають.")
        if User.query.filter(or_(User.username == username, User.email == email)).first():
            errors.append("Користувач із таким username або email уже існує.")
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("users/register.html", title="Реєстрація")
        password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        user = User(username=username, email=email, password=password_hash)
        db.session.add(user)
        db.session.commit()
        flash("Реєстрацію успішно завершено. Тепер увійдіть.", "success")
        return redirect(url_for("users.login"))
    return render_template("users/register.html", title="Реєстрація")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.profile"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            flash("Ви успішно увійшли в систему.", "success")
            next_page = request.args.get("next")
            if next_page and next_page.startswith("/") and not next_page.startswith("//"):
                return redirect(next_page)
            return redirect(url_for("users.profile"))
        flash("Неправильне ім’я користувача або пароль.", "danger")
    return render_template("users/login.html", title="Вхід")


@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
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
    return render_template("users/profile.html", title="Профіль", username=current_user.username, cookies=cookies, theme=theme)


@user_bp.route("/users-list")
@login_required
def users_list():
    users = User.query.order_by(User.id).all()
    return render_template("users/users_list.html", title="Користувачі", users=users, users_count=len(users))


@user_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Ви вийшли із системи.", "info")
    return redirect(url_for("users.login"))


@user_bp.route("/profile/theme/<theme>")
@login_required
def set_profile_theme(theme):
    if theme not in ("light", "dark"):
        flash("Невідома кольорова схема.", "danger")
        return redirect(url_for("users.profile"))
    response = make_response(redirect(url_for("users.profile")))
    response.set_cookie("profile_theme", theme, max_age=60 * 60 * 24 * 30, httponly=True, samesite="Lax")
    flash("Кольорову схему змінено.", "success")
    return response
