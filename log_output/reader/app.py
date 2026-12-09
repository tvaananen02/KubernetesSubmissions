import os
import urllib.request
import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

PORT = int(os.environ.get("PORT", "8000"))
LOG_FILE = os.environ.get("LOG_FILE", "/usr/src/app/files/log.txt")
COUNTER_FILE = os.environ.get("COUNTER_FILE", "/usr/src/app/files/pingpong.txt")
PINGPONG_URL = os.environ.get("PINGPONG_URL", "http://ping-pong-svc:2345/pings")
INFO_FILE = os.environ.get("INFO_FILE", "/usr/src/app/config/information.txt")
MESSAGE = os.environ.get("MESSAGE", "")
def last_log_line():
    try:
        with open(LOG_FILE) as f:
            lines = f.read().splitlines()
        return lines[-1] if lines else "No log yet"
    except FileNotFoundError:
        return "No log yet"

def pingpong_count():
    try:
        with urllib.request.urlopen(PINGPONG_URL, timeout=5) as response:
            return response.read().decode().strip()
    except Exception as error:
        print(f"Could not reach ping-pong: {error}", flush=True)
        return "unavailable"

def file_content():
    try:
        with open(INFO_FILE) as f:
            return f.read().strip()
    except FileNotFoundError:
        return "file not found"

app = FastAPI()

@app.get("/", response_class=PlainTextResponse)
def status():
    return (
          f"file content: {file_content()}\n"
          f"env variable: MESSAGE={MESSAGE}\n"
          f"{last_log_line()}.\n"
          f"Ping / Pongs: {pingpong_count()}"
      )
    
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)