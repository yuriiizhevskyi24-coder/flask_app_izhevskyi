import unittest
from datetime import datetime

from app import create_app
from app.extensions import db
from app.posts.models import Post, PostCategory, User


class PostsCRUDTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def seed(self):
        with self.app.app_context():
            user = User(
                username="tester",
                email="tester@example.com",
                password="testpassword"
            )
            db.session.add(user)
            db.session.flush()

            p = Post(
                title="Test post",
                content="Test content",
                posted=datetime(2026, 1, 1, 12),
                category=PostCategory.tech,
                is_active=True,
                user=user
            )
            db.session.add(p)
            db.session.commit()
            return p.id

    def test_create(self):
        r = self.client.post(
            "/post/create",
            data={
                "title": "New post",
                "content": "Body",
                "enabled": "y",
                "publish_date": "2026-01-01T12:00",
                "category": "tech",
                "submit": "Save"
            },
            follow_redirects=True
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"New post", r.data)

    def test_list(self):
        self.seed()
        self.assertIn(b"Test post", self.client.get("/post").data)

    def test_detail(self):
        self.assertEqual(
            self.client.get(f"/post/{self.seed()}").status_code,
            200
        )

    def test_update(self):
        pid = self.seed()
        r = self.client.post(
            f"/post/{pid}/update",
            data={
                "title": "Updated",
                "content": "Updated body",
                "enabled": "y",
                "publish_date": "2026-01-02T12:00",
                "category": "news",
                "submit": "Save"
            },
            follow_redirects=True
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Updated", r.data)

    def test_delete(self):
        pid = self.seed()
        r = self.client.post(
            f"/post/{pid}/delete",
            follow_redirects=True
        )
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"Test post", r.data)

    def test_404(self):
        self.assertEqual(self.client.get("/post/999").status_code, 404)


if __name__ == "__main__":
    unittest.main()