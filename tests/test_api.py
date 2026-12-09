import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import main

class ReportingAPITests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)
        self.original_data_file = main.DATA_FILE

    def tearDown(self):
        main.DATA_FILE = self.original_data_file

    def test_normal_customer_summary(self):
        response = self.client.get("/reports/customers")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["record_count"], 160)
        self.assertEqual(body["customer_count"], 5)
        self.assertEqual(sum(x["invoice_count"] for x in body["summaries"]), 160)

    def test_missing_input_returns_service_error(self):
        main.DATA_FILE = Path(__file__).parent / "missing-practice-data.csv"
        response = self.client.get("/reports/customers")
        self.assertEqual(response.status_code, 503)
        self.assertIn("Input file not found", response.json()["detail"])

    def test_invalid_constraint_returns_validation_error(self):
        response = self.client.get("/reports/customers?min_invoices=0")
        self.assertEqual(response.status_code, 422)

    def test_unknown_customer_returns_not_found(self):
        response = self.client.get("/reports/customers/UNKNOWN-CUSTOMER")
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    unittest.main(verbosity=2)
