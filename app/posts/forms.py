from flask_wtf import FlaskForm
from wtforms import (
    StringField, TextAreaField, BooleanField, SelectField,
    SelectMultipleField, DateTimeLocalField, SubmitField
)
from wtforms.validators import DataRequired, Length
from .models import PostCategory, User, Tag


class PostForm(FlaskForm):
    title = StringField("Заголовок", validators=[DataRequired(), Length(max=150)])
    content = TextAreaField("Текст поста", validators=[DataRequired()])
    enabled = BooleanField("Активний", default=True)
    publish_date = DateTimeLocalField(
        "Дата та час публікації",
        format="%Y-%m-%dT%H:%M",
        validators=[DataRequired()],
    )
    category = SelectField(
        "Категорія",
        choices=[(c.name, c.value) for c in PostCategory],
        validators=[DataRequired()],
    )
    author_id = SelectField("Автор", coerce=int, validators=[DataRequired()])
    tags = SelectMultipleField("Теги", coerce=int)
    submit = SubmitField("Зберегти")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.author_id.choices = [
            (user.id, user.username)
            for user in User.query.order_by(User.id).all()
        ]
        self.tags.choices = [
            (tag.id, tag.name)
            for tag in Tag.query.order_by(Tag.name).all()
        ]
