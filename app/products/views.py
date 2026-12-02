import os
import uuid
from datetime import datetime
from pathlib import Path
from tinydb import TinyDB
from tinydb.queries import Query
from flask import current_app, flash, redirect, render_template, request, url_for, abort
from werkzeug.utils import secure_filename
from . import product_bp
from .forms import ProductForm

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "products.json"
UPLOAD_DIR = Path(__file__).resolve().parent / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_table():
    return TinyDB(DB_PATH).table("products")


def get_product(product_id):
    return get_table().get(Query().id == product_id)


def save_image(file):
    if not file or not file.filename:
        return None
    original = secure_filename(file.filename)
    extension = Path(original).suffix.lower()
    if extension not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("Дозволено завантажувати лише PNG, JPG або JPEG.")
    filename = f"{uuid.uuid4().hex}{extension}"
    file.save(UPLOAD_DIR / filename)
    return f"uploads/{filename}"


def remove_image(relative_path):
    if not relative_path:
        return
    candidate = (Path(__file__).resolve().parent / "static" / relative_path).resolve()
    if candidate.parent == UPLOAD_DIR.resolve() and candidate.exists():
        candidate.unlink()


@product_bp.route("/product", methods=["GET"])
def product_list():
    products = sorted(get_table().all(), key=lambda item: item["id"])
    return render_template("products/products.html", title="Товари", products=products)


@product_bp.route("/product/add", methods=["GET", "POST"])
def product_add():
    form = ProductForm()
    if form.validate_on_submit():
        try:
            image_path = save_image(form.image.data)
            table = get_table()
            products = table.all()
            next_id = max((item["id"] for item in products), default=0) + 1
            product = {
                "id": next_id,
                "name": form.name.data.strip(),
                "content": form.content.data.strip(),
                "price": float(form.price.data),
                "category": form.category.data,
                "quantity": form.quantity.data,
                "image": image_path,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            table.insert(product)
            flash("Товар успішно додано.", "success")
            return redirect(url_for("products.product_list"))
        except Exception:
            current_app.logger.exception("Помилка додавання товару")
            flash("Не вдалося додати товар.", "danger")
    elif request.method == "POST":
        flash("Перевірте правильність заповнення форми.", "danger")
    return render_template("products/product_form.html", title="Додати товар", form=form, heading="Додати товар")


@product_bp.route("/product/<int:product_id>", methods=["GET"])
def product_detail(product_id):
    product = get_product(product_id)
    if product is None:
        abort(404)
    return render_template("products/detail_product.html", title=product["name"], product=product)


@product_bp.route("/product/<int:product_id>/edit", methods=["GET", "POST"])
def product_edit(product_id):
    product = get_product(product_id)
    if product is None:
        abort(404)
    form = ProductForm(obj=product)
    if request.method == "GET":
        form.price.data = product["price"]
        form.quantity.data = product["quantity"]
        form.category.data = product["category"]
    if form.validate_on_submit():
        try:
            new_image = save_image(form.image.data)
            updated = {
                "id": product["id"],
                "name": form.name.data.strip(),
                "content": form.content.data.strip(),
                "price": float(form.price.data),
                "category": form.category.data,
                "quantity": form.quantity.data,
                "image": new_image or product.get("image"),
                "created_at": product["created_at"],
            }
            get_table().update(updated, Query().id == product_id)
            if new_image and product.get("image"):
                remove_image(product["image"])
            flash("Дані товару оновлено.", "success")
            return redirect(url_for("products.product_detail", product_id=product_id))
        except Exception:
            current_app.logger.exception("Помилка редагування товару")
            flash("Не вдалося оновити товар.", "danger")
    elif request.method == "POST":
        flash("Перевірте правильність заповнення форми.", "danger")
    return render_template("products/product_form.html", title="Редагувати товар", form=form, heading="Редагувати товар", product=product)


@product_bp.route("/product/<int:product_id>/delete", methods=["POST"])
def product_delete(product_id):
    product = get_product(product_id)
    if product is None:
        abort(404)
    get_table().remove(Query().id == product_id)
    remove_image(product.get("image"))
    flash("Товар видалено.", "success")
    return redirect(url_for("products.product_list"))
