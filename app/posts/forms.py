from flask_wtf import FlaskForm
from wtforms import StringField,TextAreaField,BooleanField,SelectField,DateTimeLocalField,SubmitField
from wtforms.validators import DataRequired,Length
from .models import PostCategory
class PostForm(FlaskForm):
 title=StringField("Заголовок",validators=[DataRequired(),Length(max=150)])
 content=TextAreaField("Текст поста",validators=[DataRequired()])
 enabled=BooleanField("Активний",default=True)
 publish_date=DateTimeLocalField("Дата та час публікації",format="%Y-%m-%dT%H:%M",validators=[DataRequired()])
 category=SelectField("Категорія",choices=[(c.name,c.value) for c in PostCategory],validators=[DataRequired()])
 submit=SubmitField("Зберегти")
