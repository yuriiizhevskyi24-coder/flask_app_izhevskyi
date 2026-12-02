from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Regexp


class ContactForm(FlaskForm):
    name = StringField("Ім’я", validators=[DataRequired(), Length(min=4, max=10)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField(
        "Телефон",
        validators=[DataRequired(), Regexp(r"^\+380\d{9}$", message="Введіть номер у форматі +380XXXXXXXXX.")],
    )
    subject = SelectField(
        "Тема",
        choices=[
            ("question", "Запитання"),
            ("cooperation", "Співпраця"),
            ("feedback", "Відгук"),
            ("other", "Інше"),
        ],
        validators=[DataRequired()],
    )
    message = TextAreaField("Повідомлення", validators=[DataRequired(), Length(max=500)])
    submit = SubmitField("Надіслати")


class ProductForm(FlaskForm):
    name = StringField("Назва товару", validators=[DataRequired(), Length(min=3, max=100)])
    content = TextAreaField("Опис", validators=[DataRequired(), Length(max=2000)])
    price = StringField("Ціна", validators=[DataRequired(), Regexp(r"^\d+(\.\d{1,2})?$", message="Вкажіть додатну ціну з максимум двома знаками після коми.")])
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
    quantity = StringField("Кількість", validators=[DataRequired(), Regexp(r"^\d+$", message="Кількість має бути невід’ємним цілим числом.")])
    image = __import__("wtforms").FileField("Зображення")
    submit = SubmitField("Зберегти")
