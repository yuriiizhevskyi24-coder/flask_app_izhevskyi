# Лабораторна робота 8 — ORM. Зв'язки

## Гілка
`lab8-orm-relationships`

## Застосування змін
1. Переконайтеся, що активна гілка `lab8-orm-relationships`.
2. Замість наявних файлів використайте підготовлені файли з архіву.
3. Новий файл міграції: `migrations/versions/c81d4e9a7b20_add_users_tags_relationships.py`.
4. Активуйте вже наявне середовище `.venv`.
5. Виконайте:

```powershell
flask --app app db upgrade
flask --app app db current
```

## Підготовка демонстраційних даних

```powershell
flask --app app shell
```

```python
from app.extensions import db
from app.posts.models import User, Post, Tag, PostCategory
from datetime import datetime

u1 = User.query.filter_by(username="user1").first()
if not u1:
    u1 = User(username="user1", email="user1@example.com", password="demo-password-1")
    db.session.add(u1)
u2 = User.query.filter_by(username="user2").first()
if not u2:
    u2 = User(username="user2", email="user2@example.com", password="demo-password-2")
    db.session.add(u2)
db.session.commit()

existing = Post.query.order_by(Post.id).first()
if existing and not existing.user:
    existing.user = u2

for i in range(1, 5):
    title = f"Lab 8 demo post {i}"
    if not Post.query.filter_by(title=title).first():
        db.session.add(Post(title=title, content=f"Демонстраційний текст {i}",
                           posted=datetime.now(), category=PostCategory.tech,
                           is_active=True, user=u1 if i % 2 else u2))

tag_names = ["Tech", "ORM", "Flask"]
tags = {}
for name in tag_names:
    tag = Tag.query.filter_by(name=name).first()
    if not tag:
        tag = Tag(name=name)
        db.session.add(tag)
    tags[name] = tag
db.session.commit()

posts = Post.query.order_by(Post.id).all()
if posts:
    posts[0].tags.extend([t for t in [tags["Tech"], tags["ORM"]] if t not in posts[0].tags])
    if len(posts) > 1 and tags["Tech"] not in posts[1].tags:
        posts[1].tags.append(tags["Tech"])
    if len(posts) > 2 and tags["Flask"] not in posts[2].tags:
        posts[2].tags.append(tags["Flask"])
    if len(posts) > 3 and tags["ORM"] not in posts[3].tags:
        posts[3].tags.append(tags["ORM"])
    if len(posts) > 4 and tags["Flask"] not in posts[4].tags:
        posts[4].tags.append(tags["Flask"])
db.session.commit()
```

## Перевірка зв'язків

```python
u1 = User.query.filter_by(username="user1").first()
u2 = User.query.filter_by(username="user2").first()
[(p.id, p.title) for p in u2.posts]
[(p.id, p.title) for p in u1.posts]
post = Post.query.order_by(Post.id).first()
[t.name for t in post.tags]
tag = Tag.query.filter_by(name="Tech").first()
[(p.id, p.title) for p in tag.posts]
```

## Порівняння N+1 та оптимізованого запиту

Виконайте кожен варіант у новому `flask shell`, щоб не мати раніше завантажених ORM-об'єктів. SQL-журнал активний через `SQLALCHEMY_ECHO=True`.

**Без eager loading:**

```python
from sqlalchemy import select
from app.extensions import db
from app.posts.models import Post
stmt = select(Post).order_by(Post.id.desc())
posts = db.session.scalars(stmt).all()
for post in posts:
    print(post.title, post.user.username if post.user else None, [tag.name for tag in post.tags])
```

**Оптимізовано:**

```python
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload
from app.extensions import db
from app.posts.models import Post
stmt = (select(Post)
        .options(joinedload(Post.user), selectinload(Post.tags))
        .order_by(Post.id.desc()))
posts = db.session.scalars(stmt).all()
for post in posts:
    print(post.title, post.user.username if post.user else None, [tag.name for tag in post.tags])
```

У звіті рахуйте SELECT у SQL-журналі саме під час виконання запиту та циклу, окремо для кожного нового shell-сеансу. Занесіть фактичну кількість у таблицю методички; кількість залежить від кількості записів і від того, чи є пости без автора.
