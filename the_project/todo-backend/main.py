import os
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

PORT = int(os.environ.get("PORT", "8000"))
todos = ["Learn Kubernetes", "Finish the course project"]  # in memory for now

class TodoIn(BaseModel):
    text: str = Field(min_length=1, max_length=140)

app = FastAPI()

@app.get("/todos")
def get_todos():
    return todos

@app.post("/todos", status_code=201)
def create_todo(todo: TodoIn):
    todos.append(todo.text)
    print(f"New todo: {todo.text}", flush=True)
    return todo

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)