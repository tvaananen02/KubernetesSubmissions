import os
import time
from contextlib import asynccontextmanager
import psycopg
import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

PORT = int(os.environ["PORT"])
DB_SETTINGS = {
    "host": os.environ["POSTGRES_HOST"],
    "port": int(os.environ["POSTGRES_PORT"]),
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
    "dbname": os.environ["POSTGRES_DB"],
}

def connect():
    return psycopg.connect(**DB_SETTINGS)

def init_db():
    for _ in range(30):
        try:
            with connect() as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS counter (id INTEGER PRIMARY KEY, value INTEGER NOT NULL)"
                )
                conn.execute(
                    "INSERT INTO counter (id, value) VALUES (1, 0) ON CONFLICT (id) DO NOTHING"
                )
            print("Connected to the database", flush=True)
            return
        except psycopg.OperationalError as error:
            print(f"Database not ready yet: {error}", flush=True)
            time.sleep(2)
    raise RuntimeError("Could not connect to the database")

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/pingpong", response_class=PlainTextResponse)
def pingpong():
    with connect() as conn:
        value = conn.execute(
            "UPDATE counter SET value = value + 1 WHERE id = 1 RETURNING value"
        ).fetchone()[0]
    return f"pong {value - 1}"

@app.get("/pings", response_class=PlainTextResponse)
def pings():
    with connect() as conn:
        value = conn.execute("SELECT value FROM counter WHERE id = 1").fetchone()[0]
    return str(value)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)