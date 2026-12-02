import unittest
from app import app


class ProductBlueprintTestCase(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()

    def test_product_list_page(self):
        response = self.client.get("/product")
        self.assertEqual(response.status_code, 200)

    def test_add_product_page(self):
        response = self.client.get("/product/add")
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
