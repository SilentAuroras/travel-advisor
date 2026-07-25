# Azure Imports
import azure.functions as func
import logging

# Import custom consumers
from consumers.holidays import holiday_summary
from consumers.weather import weather_summary

# Define azure function
app = func.FunctionApp()

# Queue triggered function
@app.route("data_collector")
@app.function_name(name="data_collector")
@app.queue_trigger(arg_name="msg", queue_name="%QUEUE_NAME%", connection="AzureWebJobsStorage")
@app.cosmos_db_output(arg_name="outputRecord", database_name="%DATABASE_NAME%", container_name="%CONTAINER_NAME%", connection="CosmosDBConnection")
def poll_queue(msg: func.QueueMessage, outputRecord: func.Out[func.Document]):

    # Pull messages from the queue
    month = msg.get_body().decode('utf-8')

    # Log the month from queue
    logging.info(f'Python queue trigger function processed a queue item: {month}')

    # Iterate over messages and call consumers, create dictionary
    month_record = {
        "id": month,
        "month": month,
        "holiday_str": holiday_summary(month),
        "monthly_weather": weather_summary(month),
    }

    # Write to CosmosDB
    outputRecord.set(func.Document.from_dict(month_record))