from datetime import datetime

from flask import flash, redirect, render_template, url_for
from flask_wtf import FlaskForm
from wtforms import SubmitField

from ..extensions import db
from . import post_bp
from .forms import PostForm
from .models import Post, PostCategory, User, Tag


class DeletePostForm(FlaskForm):
    submit = SubmitField("Підтвердити видалення")


@post_bp.route("/post")
def all_posts():
    posts = db.session.scalars(
        db.select(Post)
        .where(Post.is_active.is_(True))
        .order_by(Post.posted.desc())
    ).all()
    return render_template("posts/all_posts.html", posts=posts, title="Пости")


@post_bp.route("/post/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()
    if not form.publish_date.data:
        form.publish_date.data = datetime.now().replace(second=0, microsecond=0)

    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            content=form.content.data,
            posted=form.publish_date.data,
            category=PostCategory(form.category.data),
            is_active=bool(form.enabled.data),
            user=db.session.get(User, form.author_id.data),
            tags=[db.session.get(Tag, tag_id) for tag_id in form.tags.data],
        )
        db.session.add(post)
        db.session.commit()
        flash("Пост успішно створено.", "success")
        return redirect(url_for("posts.all_posts"))

    return render_template("posts/add_post.html", form=form, title="Створити пост")


@post_bp.route("/post/<int:id>")
def detail_post(id):
    post = db.get_or_404(Post, id)
    return render_template("posts/detail_post.html", post=post, title=post.title)


@post_bp.route("/post/<int:id>/update", methods=["GET", "POST"])
def update_post(id):
    post = db.get_or_404(Post, id)
    form = PostForm()

    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.is_active = bool(form.enabled.data)
        post.posted = form.publish_date.data
        post.category = PostCategory(form.category.data)
        post.user = db.session.get(User, form.author_id.data)
        post.tags = [db.session.get(Tag, tag_id) for tag_id in form.tags.data]
        db.session.commit()
        flash("Пост успішно оновлено.", "success")
        return redirect(url_for("posts.detail_post", id=post.id))

    if not form.is_submitted():
        form.title.data = post.title
        form.content.data = post.content
        form.enabled.data = post.is_active
        form.publish_date.data = post.posted
        form.category.data = post.category.name
        if post.user_id:
            form.author_id.data = post.user_id
        form.tags.data = [tag.id for tag in post.tags]

    return render_template(
        "posts/add_post.html",
        form=form,
        title="Редагувати пост",
        post=post,
    )


@post_bp.route("/post/<int:id>/delete", methods=["GET", "POST"])
def delete_post(id):
    post = db.get_or_404(Post, id)
    form = DeletePostForm()

    if form.validate_on_submit():
        db.session.delete(post)
        db.session.commit()
        flash("Пост успішно видалено.", "success")
        return redirect(url_for("posts.all_posts"))

    return render_template(
        "posts/delete_confirm.html",
        post=post,
        form=form,
        title="Видалення поста",
    )
