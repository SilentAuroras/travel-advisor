import logging
import os
from urllib.parse import parse_qs

# Azure imports
import azure.functions as func

# Define app and allow anonymous access
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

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

    # TODO - call analyzer and return table

    # Return response
    return func.HttpResponse("ok")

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