from flask import redirect, render_template, request, url_for

from . import user_bp


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name = name.upper()
    age = request.args.get("age", None, int)
    return render_template("users/hi.html", name=name, age=age, title="Привітання")


@user_bp.route("/admin")
def admin():
    target_url = url_for("users.greetings", name="administrator", age=45, _external=False)
    return redirect(target_url)
