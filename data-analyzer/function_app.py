import json
import logging
import os
import pandas as pd

# Azure imports
import azure.functions as func
from azure.cosmos import CosmosClient

# Define Function
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# Pull database connections from Function env variables
DATABASE_NAME = os.getenv("DATABASE_NAME")
CONTAINER_NAME = os.getenv("CONTAINER_NAME")
COSMOS_DB_CONNECTION = os.getenv("CosmosDBConnection")

# Query cosmos and return formatted response
@app.route(route="get_table/{month}", methods=['GET'])
def get_table(req: func.HttpRequest) -> func.HttpResponse:

    # Parse month from parameter
    month = req.route_params.get("month")

    # Cast as int
    try:
        month = int(month)

    except (TypeError, ValueError):
        return func.HttpResponse("Invalid month provided", status_code=400)

    # Check type for month and in proper range
    if type(month) is not int or (month not in range(1, 13)):

        # Log error
        logging.error(f"Data analyzer error - invalid month from queue: {month}")

        # Return error - not int or within month range
        return func.HttpResponse("Invalid month provided", status_code=400)

    # Check for missing cosmos env variables
    if not DATABASE_NAME or not CONTAINER_NAME or not COSMOS_DB_CONNECTION:

        # Return generic database error code
        return func.HttpResponse("Database error", status_code=500)

    # Setup cosmos client and container
    cosmos_client = CosmosClient.from_connection_string(COSMOS_DB_CONNECTION)
    cosmos_container = cosmos_client.get_database_client(DATABASE_NAME).get_container_client(CONTAINER_NAME)

    # Try database connection
    try:

        # Read item using month as key
        record = cosmos_container.read_item(item=str(month), partition_key=month)

        # Logging
        logging.info(f"Data analyzer successfully read from cosmos")

    # Database connection issues
    except Exception as e:

        # Log connection issue
        logging.exception(f"Error reading from cosmosdb {e}")

        # Return error
        return func.HttpResponse("Database connection issue", status_code=500)

    # Clean up response and flatten json
    df = pd.json_normalize(record)

    # Filter returned df
    df_subset = df[[
        'month',
        'holiday_str',
        "monthly_weather.avg_daily_temperature_2m_min",
        "monthly_weather.avg_daily_temperature_2m_max",
        "monthly_weather.avg_daily_daylight_duration",
        "monthly_weather.avg_daily_precipitation_sum"
    ]]

    # Convert do dictionary
    result = df_subset.to_dict(orient="records")[0]

    # Return response
    return func.HttpResponse(
        json.dumps(result),
        status_code=200,
        mimetype='application/json'
    )