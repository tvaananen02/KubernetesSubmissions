import os
import time
from contextlib import asynccontextmanager

import psycopg
import uvicorn
import logging
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("todo-backend")

MAX_TODO_LENGTH = int(os.environ["TODO_MAX_LENGTH"])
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
                    "CREATE TABLE IF NOT EXISTS todos (id SERIAL PRIMARY KEY, text VARCHAR(140) NOT NULL)"
                )
            logger.info("Connected to the database")
            return
        except psycopg.OperationalError as error:
            logger.warning(f"Database not ready yet: %s", error)
            time.sleep(2)
    raise RuntimeError("Could not connect to the database")

class TodoIn(BaseModel):
    text: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/todos")
def get_todos():
    with connect() as conn:
        rows = conn.execute("SELECT text FROM todos ORDER BY id").fetchall()
    return [row[0] for row in rows]

@app.post("/todos", status_code=201)
def create_todo(todo: TodoIn):
    text = todo.text.strip()
    if not text:
        logger.warning("Rejected a todo item: empty text")
        raise HTTPException(status_code=400, detail="Todo cannot be empty")

    if len(text) > MAX_TODO_LENGTH:
        logger.warning(
            'Rejected todo: %d characters (limit %d): "%s"', len(text), MAX_TODO_LENGTH, text
        )
        raise HTTPException(
            status_code=400, detail=f"Todo is too long (max {MAX_TODO_LENGTH} characters)"
        )

    with connect() as conn:
        conn.execute("INSERT INTO todos (text) VALUES (%s)", (text,))
    logger.info('Created todo: %d characters: "%s"', len(text), text)
    return {"text": text}
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)