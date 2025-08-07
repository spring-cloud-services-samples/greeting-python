import os
from flask import Flask, request
from eureka import init_client

app = Flask(__name__)

port = int(os.getenv('PORT', '8080'))
init_client(port)

@app.route('/greeting')
def greeting():
    salutation = request.args.get('salutation', 'Hello')
    name = request.args.get('name', 'Bob')
    
    return f"{salutation}, {name}!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
