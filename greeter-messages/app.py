import os
import asyncio
from flask import Flask, request
from eureka_client import EurekaServerClient


app = Flask(__name__)

@app.route('/greeting')
def greeting():
    salutation = request.args.get('salutation', 'Hello')
    name = request.args.get('name', 'Bob')
    
    return f"{salutation}, {name}!"

if __name__ == '__main__':
    port = int(os.getenv('PORT', '8080'))
    eureka_client = EurekaServerClient(port)
    asyncio.run(eureka_client.start())
    app.run(host='0.0.0.0', port=port)
