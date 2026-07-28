import calendar
import openmeteo_requests
import requests_cache

from retry_requests import retry
from datetime import date

# Return average max temp for a given month (integer)
def weather_summary(month):

    # Pull history from 2025
    year = 2025

    # Setup start and end dates for month
    start = date(year, int(month), 1)
    end_date = calendar.monthrange(year, int(month))[1]
    end = date(year, int(month), end_date)

    # Setup cache and client
    cache = requests_cache.CachedSession(backend='memory', expire_after=300)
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
        "daily": [
            "temperature_2m_min", 
            "temperature_2m_max", 
            "daylight_duration", 
            "precipitation_sum"
        ],
    }

    # Parse response
    responses = open_meteo_client.weather_api(url, params=params)
    response = responses[0]

    # Parse daily data
    dailies = response.Daily()
    daily_temperature_2m_min = dailies.Variables(0).ValuesAsNumpy()
    daily_temperature_2m_max = dailies.Variables(1).ValuesAsNumpy()
    daily_daylight_duration = dailies.Variables(2).ValuesAsNumpy()
    daily_precipitation_sum = dailies.Variables(3).ValuesAsNumpy()

    # Calculate averages
    monthly_weather = dict()
    monthly_weather['avg_daily_temperature_2m_min'] = int(sum(daily_temperature_2m_min) // len(daily_temperature_2m_min))
    monthly_weather['avg_daily_temperature_2m_max'] = int(sum(daily_temperature_2m_max) // len(daily_temperature_2m_max))
    monthly_weather['avg_daily_daylight_duration'] = int(sum(daily_daylight_duration) // len(daily_daylight_duration)) // 3600
    monthly_weather['avg_daily_precipitation_sum'] = int(sum(daily_precipitation_sum) // len(daily_precipitation_sum))

    # Return monthly dict
    return monthly_weather