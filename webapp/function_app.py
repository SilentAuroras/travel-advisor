import logging
import os
import requests
import time
from urllib.parse import parse_qs

# Azure imports
import azure.functions as func

# Define app and allow anonymous access
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# Analyzer url from env
ANALYZER_HOST = os.getenv("ANALYZER_HOST")

# Default route for index
@app.route(route="", methods=['GET'])
def main(req: func.HttpRequest) -> func.HttpResponse:
    
    # Read index.html
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    with open(html_path, "r", encoding="utf-8") as file:
        html = file.read()
    
    # Return index.html
    return func.HttpResponse(html, mimetype="text/html")

# Submit endpoint - write request to queue
@app.route(route="submit", methods=["POST"])
@app.queue_output(arg_name="msg", queue_name="%QUEUE_NAME%", connection="AzureWebJobsStorage")
def submit(req: func.HttpRequest, msg: func.Out[str]) -> func.HttpResponse:

    # Build body
    body = req.get_body().decode("utf-8", errors="ignore")
    form = parse_qs(body)

    # Parse input
    input_month = form.get("month", [""])[0]

    # Add month to the queue
    msg.set(input_month)

    # Logging
    logging.info(f'Month {input_month} added to the queue')

    # Quick sleep
    time.sleep(1)

    # Call analyzer
    try:
        response = requests.get(f"https://{ANALYZER_HOST}/get_table/{input_month}")
        payload = response.json()

        # Parse response and return html table
        html = f"""
        <html>
            <head></head>
            <body>
                Showing statistics for Tokyo
                <br><br>
                You selected the month: {payload["month"]}
                <br>
                Statistics:
                <br><br>
                <table>
                    <tr>
                        <th>Month</th>
                        <th>{payload["month"]}</th>
                    </tr>
                    <tr>
                        <th>Holidays</th>
                        <th>{payload["holiday_str"]}</th>
                    </tr>
                    <tr>
                        <th>Daily Temperature Min (Celsius)</th>
                        <th>{payload["monthly_weather.avg_daily_temperature_2m_min"]}</th>
                    </tr>
                    <tr>
                        <th>Daily Temperature Max (Celsius)</th>
                        <th>{payload["monthly_weather.avg_daily_temperature_2m_max"]}</th>
                    </tr>
                    <tr>
                        <th>Average Daylight (Hours)</th>
                        <th>{payload["monthly_weather.avg_daily_daylight_duration"]}</th>
                    </tr>
                    <tr>
                        <th>Average Daily Precipitation</th>
                        <th>{payload["monthly_weather.avg_daily_precipitation_sum"]}</th>
                    </tr>
                </table>
            </body>
        </html>
        """

        # Return response and table
        return func.HttpResponse(html, mimetype="text/html")

    # Catch error
    except Exception as e:

        # Log error
        logging.error(f"Error calling analyzer function: {e}")

        # Simple response
        return func.HttpResponse("Error calling data analyzer", status_code=500)

# Echo user input route for testing - not routed by default by index.html
@app.route(route="echo_user_input", methods=["POST"])
def echo_user_input(req: func.HttpRequest) -> func.HttpResponse:

    # Build body
    body = req.get_body().decode("utf-8", errors="ignore")
    form = parse_qs(body)

    # Parse input
    input_text = form.get("month", [""])[0]
    
    # Return input text
    return func.HttpResponse(f"You entered: {input_text}")

# Simple health check endpoint - return 200
@app.route(route="health_check", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    
    # Return 200 healthy
    return func.HttpResponse("I'm healthy", status_code=200)