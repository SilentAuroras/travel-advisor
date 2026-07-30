# Azure Imports
import azure.functions as func
import json
import logging

# Import custom consumers
from consumers.holidays import holiday_summary
from consumers.weather import weather_summary

# Define azure function
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# Queue triggered function
@app.queue_trigger(arg_name="msg", queue_name="%QUEUE_NAME%", connection="AzureWebJobsStorage")
@app.cosmos_db_output(arg_name="outputRecord", database_name="%DATABASE_NAME%", container_name="%CONTAINER_NAME%", connection="CosmosDBConnection")
def poll_queue(msg: func.QueueMessage, outputRecord: func.Out[str]):

    try:

        # Pull messages from the queue
        queue_resp = msg.get_body().decode('utf-8')

        # Log message from queue
        logging.info(f'Received message from queue: {queue_resp}')

        # Force int
        month = int(queue_resp)

        # Iterate over messages and call consumers, create dictionary
        month_record = {
            "id": str(month),
            "month": month,
            "holiday_str": holiday_summary(month),
            "monthly_weather": weather_summary(month),
        }

        # Convert to json for cosmosdb
        record = json.dumps(month_record, default=str)

        # Write to CosmosDB
        outputRecord.set(record)

        # Log the month from queue
        logging.info(f'Python queue trigger function processed a queue item: {month}')

    except Exception as e:

        # Logging error
        logging.error("Error parsing queue item")