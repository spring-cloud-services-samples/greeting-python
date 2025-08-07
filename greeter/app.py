"""Flask application for the greeter service."""

import os
import logging
from flask import Flask, request
from eureka import init_client, call_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

try:
    init_client()
    logger.info("Eureka client initialized successfully")
except (ValueError, ImportError, OSError) as e:
    logger.error("Failed to initialize Eureka client: %s", e)

@app.route('/hello')
def hello():
    """Handle hello requests by calling the greeter-messages service."""
    salutation = request.args.get('salutation', 'Hello')
    name = request.args.get('name', 'Bob')

    return call_service("GREETER-MESSAGES", f"/greeting?salutation={salutation}&name={name}")

if __name__ == '__main__':
    port = int(os.getenv('PORT', '8080'))
    app.run(host='0.0.0.0', port=port)
