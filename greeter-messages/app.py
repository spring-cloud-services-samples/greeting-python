import os
import logging
from flask import Flask, request
from eureka import init_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

port = int(os.getenv('PORT', '8080'))

try:
    init_client(port)
    logger.info("Eureka client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Eureka client: {e}")

@app.route('/greeting')
def greeting():
    salutation = request.args.get('salutation', 'Hello')
    name = request.args.get('name', 'Bob')
    
    logger.info(f"Greeting request: salutation='{salutation}', name='{name}'")
    return f"{salutation}, {name}!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
