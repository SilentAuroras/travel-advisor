import calendar
import openmeteo_requests
import requests_cache

from retry_requests import retry
from datetime import date

# Return average max temp for a given month (integer)
def weather_summary(month) -> int:

    # Pull history from 2025
    year = 2025

    # Setup start and end dates for month
    start = date(year, int(month), 1)
    end_date = calendar.monthrange(year, int(month))[1]
    end = date(year, int(month), end_date)

    # Setup cache and client
    cache = requests_cache.CachedSession('.cache', expire_after=300)
    retry_session = retry(cache, retries=3, backoff_factor=0.2)

    # Setup openmeteo client
    open_meteo_client = openmeteo_requests.Client(session=retry_session)

    # Setup URL and parameters
    url = "https://historical-forecast-api.open-meteo.com/v1/forecast"

    # Parameters for Tokyo - Latitude - 35.652832 - Longitude - 139.839478
    params = {
        "latitude": 35.652832,
        "longitude": 139.839478,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": "temperature_2m_max"
    }

    # Parse response
    responses = open_meteo_client.weather_api(url, params=params)
    response = responses[0]

    # Parse daily data
    dailies = response.Daily()
    dailies_temps = dailies.Variables(0).ValuesAsNumpy()

    # Calculate average temp
    avg_month_temp_high = sum(dailies_temps) // len(dailies_temps)

    # Return monthly temp - integer
    return int(avg_month_temp_high)