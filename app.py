import os
import socket

import redis
from flask import Flask

app = Flask(__name__)
cache = redis.Redis(host="redis", port=6379)
VERSION = os.getenv("APP_VERSION", "v2")


@app.get("/")
def hello():
    count = cache.incr("hits")
    pod = socket.gethostname()
    return f"Hello World! Version: {VERSION}. Visits: {count}. Pod: {pod}\n"
