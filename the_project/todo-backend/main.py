import os
import time
from contextlib import asynccontextmanager

import psycopg
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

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
            print("Connected to the database", flush=True)
            return
        except psycopg.OperationalError as error:
            print(f"Database not ready yet: {error}", flush=True)
            time.sleep(2)
    raise RuntimeError("Could not connect to the database")

class TodoIn(BaseModel):
    text: str = Field(min_length=1, max_length=140)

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
    with connect() as conn:
        conn.execute("INSERT INTO todos (text) VALUES (%s)", (todo.text,))
    print(f"New todo: {todo.text}", flush=True)
    return todo

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)