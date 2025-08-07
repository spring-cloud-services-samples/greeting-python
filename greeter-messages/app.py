"""Flask application for the greeter-messages service."""

import os
import logging
from flask import Flask, request
from eureka import init_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

try:
    init_client()
    logger.info("Eureka client initialized successfully")
except (ValueError, ImportError, OSError) as e:
    logger.error("Failed to initialize Eureka client: %s", e)

@app.route('/greeting')
def greeting():
    """Handle greeting requests."""
    salutation = request.args.get('salutation', 'Hello')
    name = request.args.get('name', 'Bob')

    logger.info("Greeting request: salutation='%s', name='%s'", salutation, name)
    return f"{salutation}, {name}!"

if __name__ == '__main__':
    port = int(os.getenv('PORT', '8080'))
    app.run(host='0.0.0.0', port=port)
