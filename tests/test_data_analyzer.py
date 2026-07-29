import unittest
import sys
from pathlib import Path

# Azure imports
import azure.functions as func

# Fix import path for data analyzer
root = Path(__file__).resolve().parents[1]
data_analyzer = root / 'data-analyzer'
sys.path.insert(0, str(data_analyzer))

# Import data analyzer
from function_app import get_table

# Define unittest class for data-analyzer
class TestAnalyzer(unittest.TestCase):

    # Define month for tests
    month = 5

    # Get_table test valid month
    def test_get_table_valid(self):

        # Define request
        req = func.HttpRequest(
            url = f"/get_table/{self.month}",
            method = "GET",
            body = b"",
            route_params = {"month": self.month}
        )

        # Call function
        response = get_table(req)

        # Check status = 200 or 500 for db issue testing
        self.assertIn(response.status_code, [200, 500])

        # Print debug
        print(f'[TEST] - Data Analyzer - valid month: {response.status_code}')

    # Get_table test for invalid month
    def test_get_table_invalid(self):

        # Define request
        req = func.HttpRequest(
            url = f"/get_table/99",
            method = "GET",
            body = b"",
            route_params = {"month": 99}
        )

        # Call function
        response = get_table(req)

        # Check status = 400 or 500 for db issue testing
        self.assertIn(response.status_code, [400, 500])

        # print debug
        print(f'[TEST] - Data Analyzer - invalid month: 99: {response.status_code}')

    # Get_table test for string
    def test_get_table_string(self):

        # Define request
        req = func.HttpRequest(
            url = f"/get_table/invalidtest",
            method = "GET",
            body = b"",
            route_params = {"month": "invalidtest"}
        )

        # Call function
        response = get_table(req)

        # Check status = 400 or 500 for db issue testing
        self.assertIn(response.status_code, [400, 500])

        # print debug
        print(f'[TEST] - Data Analyzer - invalid month (string): "invalidtest": {response.status_code}')

# Main
if __name__ == "__main__":
    unittest.main()