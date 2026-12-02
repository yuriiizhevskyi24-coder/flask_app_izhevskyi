from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, IntegerField, DecimalField, FileField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from flask_wtf.file import FileAllowed, FileSize


class ProductForm(FlaskForm):
    name = StringField("Назва товару", validators=[DataRequired(), Length(min=3, max=100)])
    content = TextAreaField("Опис", validators=[DataRequired(), Length(max=2000)])
    price = DecimalField("Ціна", places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    category = SelectField(
        "Категорія",
        choices=[
            ("electronics", "Електроніка"),
            ("computers", "Комп’ютери"),
            ("accessories", "Аксесуари"),
            ("other", "Інше"),
        ],
        validators=[DataRequired()],
    )
    quantity = IntegerField("Кількість одиниць", validators=[DataRequired(), NumberRange(min=0)])
    image = FileField("Зображення", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png"], "Дозволено лише PNG, JPG або JPEG."), FileSize(max_size=2 * 1024 * 1024)])
    submit = SubmitField("Зберегти товар")
