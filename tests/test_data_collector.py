import unittest
import numpy as np
import os
import sys
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from unittest import mock
from pathlib import Path

# Azure imports
import azure.functions as func

# Fix path for data collector imports
root = Path(__file__).resolve().parents[1]
data_collector = root / 'data-collector'
sys.path.insert(0, str(data_collector))

# Import custom consumers
from consumers.holidays import holiday_summary
from consumers.weather import weather_summary
from function_app import poll_queue

# Define unittest class for data-collector consumers
class TestConsumers(unittest.TestCase):

    # Define same month for most tests
    month = 5

    # Holiday test
    def test_holiday_summary(self):

        # Test with expected holiday
        holiday_expected = holiday_summary(self.month)
        self.assertIsInstance(holiday_expected, str)

        # Print
        print(f'[TEST] - Collector - May Holiday Expected: {holiday_expected}')

    # Holiday test empty month
    def test_holiday_empty(self):

        # Month with no major travel holiday
        holiday_empty = holiday_summary(11)
        self.assertIs(holiday_empty, "")

        # Print
        print(f'[TEST] - Collector - November Not Expected: {holiday_empty}')

    # Weather test
    def test_weather_summary(self):

        # Define expected keys in dictionary
        keys = [
            'avg_daily_temperature_2m_min',
            'avg_daily_temperature_2m_max',
            'avg_daily_daylight_duration',
            'avg_daily_precipitation_sum',
        ]

        # Call function
        monthly_weather = weather_summary(self.month)

        # Test that all keys exist and types
        for key in keys:

            # Check not none
            self.assertIsNotNone(monthly_weather[key])

            # Check type
            self.assertIsInstance(monthly_weather[key], (int, np.float32))

            # Print out test values
            print(f'[TEST] - Collector - {key}: {monthly_weather[key]}')

    # Test to write SQLLite file locally
    def test_weather_local_write(self):

        # Flask
        app = Flask(__name__)

        # Write to test directory
        script_dir = Path(__file__) .resolve().parent

        # SqlAlchemy setup path
        sql_path = script_dir / 'weather.sqlite3'
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{sql_path}'
        db = SQLAlchemy(app)

        # Monthly pull
        monthly_weather = weather_summary(self.month)

        # Define sqlalchemy schema
        class Weather(db.Model):
            id = db.Column(db.Integer, primary_key=True)
            avg_daily_temperature_2m_min = db.Column(db.Integer)
            avg_daily_temperature_2m_max = db.Column(db.Integer)
            avg_daily_daylight_duration = db.Column(db.Integer)
            avg_daily_precipitation_sum = db.Column(db.Integer)

        # Convert
        with app.app_context():

            # Create table
            db.create_all()

            # Convert dict
            weather = Weather(**monthly_weather)

            # Write to sqlite
            db.session.add(weather)
            db.session.commit()

        # Test that file created
        self.assertTrue(os.path.isfile(sql_path))

        # Write debug
        print(f'[TEST] - Collector - SQLite file created: {sql_path}')

# Define unittest class for data-collector
class TestCollector(unittest.TestCase):

    # Define month
    month = 5

    # Unittest for data-collector - using mock object
    def test_poll_queue(self):

        # Month to utf-8 for queue
        month = str(self.month).encode('utf-8')

        # Msg mock
        msg = func.QueueMessage(body=month)

        # Mock output
        out = mock.Mock()

        # Call the function
        poll_queue(msg, out)

        # Verify output
        out.set.assert_called_once()

        # Parse response
        document = out.set.call_args.args[0]

        # Document check
        self.assertIsInstance(document, func.Document)

        # Print
        print(f'[TEST] - Collector - Written to and from queue: {document}')

# Main
if __name__ == "__main__":
    unittest.main()