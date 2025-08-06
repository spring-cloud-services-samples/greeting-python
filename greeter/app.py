import os
from flask import Flask, request
from shared import EurekaServerClient

app = Flask(__name__)

@app.route('/greet')
def greet():
    name = request.args.get('name', 'World')
    return f"Greetings, {name}!"

if __name__ == '__main__':
    port = int(os.getenv("PORT", '8080'))
    eureka_client = EurekaServerClient(port)
    eureka_client.start()
    app.run(host='0.0.0.0', port=port) 