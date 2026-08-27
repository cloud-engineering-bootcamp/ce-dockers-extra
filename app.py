"""
Tiny Flask app used for the Docker bootcamp exercises.

It does two things on purpose:
1. Serves a page that counts how many times it's been visited (stored in Redis)
   -> shows why containers need separate storage for anything that must persist.
2. Reads a GREETING_NAME environment variable
   -> shows how to configure a container without changing its code.
"""
import os
from flask import Flask
import redis

app = Flask(__name__)
cache = redis.Redis(host="redis", port=6379, db=0)
name = os.environ.get("GREETING_NAME", "World")


def get_visit_count():
    try:
        count = cache.incr("visits")
        return count
    except redis.exceptions.ConnectionError:
        return None


@app.route("/")
def hello():
    count = get_visit_count()
    if count is None:
        return f"Hello, {name}! (Redis not reachable yet - visit count unavailable)"
    return f"Hello, {name}! This page has been visited {count} times.\n"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
