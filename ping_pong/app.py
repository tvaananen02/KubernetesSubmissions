import os

import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

PORT = int(os.environ.get("PORT", "8000"))
counter = 0 
app = FastAPI()

@app.get("/pingpong", response_class=PlainTextResponse)
def pingpong():
    global counter
    response = f"pong {counter}"
    counter += 1
    return response

@app.get("/pings", response_class=PlainTextResponse)
def pings():
    return str(counter)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)