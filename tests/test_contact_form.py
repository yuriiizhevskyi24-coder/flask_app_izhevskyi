import unittest
from app import app


class ContactFormTestCase(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()

    def test_contact_page_loads(self):
        response = self.client.get("/contacts")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Email", response.data)

    def test_valid_contact_submission_redirects(self):
        response = self.client.post("/contacts", data={
            "name": "Yurii",
            "email": "yurii@example.com",
            "phone": "+380123456789",
            "subject": "question",
            "message": "Test message",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"].endswith("/contacts"), True)

    def test_invalid_contact_submission_is_rejected(self):
        response = self.client.post("/contacts", data={
            "name": "AB",
            "email": "wrong",
            "phone": "123",
            "subject": "question",
            "message": "x" * 501,
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("Перевірте".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
