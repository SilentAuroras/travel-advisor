import importlib.util
import unittest
from unittest import mock
from pathlib import Path

# Azure imports
import azure.functions as func

# Fix path for webapp imports
root = Path(__file__).resolve().parents[1]
webapp_root = root / "webapp" / "function_app.py"
spec = importlib.util.spec_from_file_location("webapp_function_app", webapp_root)
webapp_modules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(webapp_modules)

# Import webapp functions
main = webapp_modules.main
submit = webapp_modules.submit
echo_user_input = webapp_modules.echo_user_input
health_check = webapp_modules.health_check

# Define unittest class for webapp
class TestWebapp(unittest.TestCase):

    # Define month
    month = 5

    # Main
    def test_main_route(self):

        # Define request
        req = func.HttpRequest(
            method = "GET",
            body = b'month=5',
            url = '/',
        )

        # Call function
        response = main(req)

        # Check status = 200
        self.assertIs(response.status_code, 200)

        # Print
        print(f'[TEST] - Webapp - main: {response.status_code}')

    # Submit
    def test_submit(self):

        # Define request
        req = func.HttpRequest(
            method = "POST",
            body = b'month=5',
            url = '/submit',
            params={'month': self.month}
        )

        # Mock message
        msg = mock.Mock()

        # Call submit function
        response = submit(req, msg)

        # Check status 500 - since can not connect to analyzer
        self.assertEqual(response.status_code, 500)

        # print
        print(f'[TEST] - Webapp - submit: {response.status_code}')

    # Echo user input
    def test_echo_user_input(self):

        # Define request
        req = func.HttpRequest(
            method = "POST",
            body = b'month=5',
            url = '/echo_user_input',
            params = {'month': self.month }
        )

        # Call function
        response = echo_user_input(req)

        # Check status = 200
        self.assertIs(response.status_code, 200)

        # Check echos input
        self.assertEqual(response.get_body(), b"You entered: 5")

        # Print
        print(f'[TEST] - Webapp - echo_user_input: {response.get_body()}')

    # Health Check
    def test_health_check(self):

        # Define request
        req = func.HttpRequest(
            method = 'GET',
            body = b'',
            url = "/healh_check"
        )

        # Call function
        response = health_check(req)

        # Check status code = 200
        self.assertEqual(response.status_code, 200)

        # Check content = healthy
        self.assertEqual(response.get_body(), b"I'm healthy")

        # Print
        print(f'[TEST] - Webapp - health_check: {response.get_body()}')

# Main
if __name__ == "__main__":
    unittest.main()