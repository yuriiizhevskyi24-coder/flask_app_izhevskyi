import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app import app
from app.products import views


class ProductCrudTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "products.json"
        self.upload_path = Path(self.temp_dir.name) / "uploads"
        self.upload_path.mkdir()
        self.db_patch = patch.object(views, "DB_PATH", self.db_path)
        self.upload_patch = patch.object(views, "UPLOAD_DIR", self.upload_path)
        self.db_patch.start()
        self.upload_patch.start()
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, MAX_CONTENT_LENGTH=2 * 1024 * 1024)
        self.client = app.test_client()

    def tearDown(self):
        self.db_patch.stop()
        self.upload_patch.stop()
        self.temp_dir.cleanup()

    def product_data(self, **extra):
        data = {
            "name": "Test Laptop",
            "content": "Test product description",
            "price": "1250.50",
            "category": "electronics",
            "quantity": "5",
        }
        data.update(extra)
        return data

    def test_create_and_read_product(self):
        response = self.client.post("/product/add", data=self.product_data(), follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Laptop", response.data)
        response = self.client.get("/product/1")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"1250.50", response.data)

    def test_edit_product_keeps_id_and_created_at(self):
        self.client.post("/product/add", data=self.product_data())
        before = views.get_product(1)
        response = self.client.post("/product/1/edit", data=self.product_data(name="Updated Laptop"))
        self.assertEqual(response.status_code, 302)
        after = views.get_product(1)
        self.assertEqual(after["id"], before["id"])
        self.assertEqual(after["created_at"], before["created_at"])
        self.assertEqual(after["name"], "Updated Laptop")

    def test_delete_product(self):
        self.client.post("/product/add", data=self.product_data())
        response = self.client.post("/product/1/delete")
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(views.get_product(1))

    def test_invalid_product_is_rejected(self):
        response = self.client.post("/product/add", data=self.product_data(name="AB"))
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(views.get_product(1))

    def test_missing_product_returns_404(self):
        response = self.client.get("/product/999")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
