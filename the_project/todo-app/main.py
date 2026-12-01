import html
import json
import os
import threading
import time
import urllib.request
from contextlib import asynccontextmanager
import uvicorn
from fastapi import BackgroundTasks, FastAPI, Form
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse

PORT = int(os.environ.get("PORT", "8000"))
IMAGE_DIR = os.environ.get("IMAGE_DIR", "/usr/src/app/files")
IMAGE_URL = os.environ.get("IMAGE_URL", "https://picsum.photos/1200")
MAX_AGE = int(os.environ.get("IMAGE_MAX_AGE", "600"))
IMAGE_PATH = os.path.join(IMAGE_DIR, "image.jpg")
TODO_BACKEND_URL = os.environ.get("TODO_BACKEND_URL", "http://todo-backend-svc:2345/todos")

fetch_lock = threading.Lock()

def image_age():
    try:
        return time.time() - os.path.getmtime(IMAGE_PATH)
    except FileNotFoundError:
        return None

def fetch_image():
    if not fetch_lock.acquire(blocking=False):
        return
    try:
        os.makedirs(IMAGE_DIR, exist_ok=True)
        tmp_path = IMAGE_PATH + ".tmp"
        with urllib.request.urlopen(IMAGE_URL, timeout=10) as response, open(tmp_path, "wb") as f:
            f.write(response.read())
        os.replace(tmp_path, IMAGE_PATH)
        print("Fetched a new image", flush=True)
    finally:
        fetch_lock.release()

def get_todos():
    try:
        with urllib.request.urlopen(TODO_BACKEND_URL, timeout=5) as response:
            return json.loads(response.read())
    except Exception as error:
        print(f"Could not fetch todos: {error}", flush=True)
        return None

def send_todo(text):
    request = urllib.request.Request(
        TODO_BACKEND_URL,
        data=json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5):
            pass
    except Exception as error:
        print(f"Could not create todo: {error}", flush=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Server started in port {PORT}", flush=True)
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/", response_class=HTMLResponse)
def root():
    todos = get_todos()
    if todos is None:
        todo_items = "<li>Could not load todos</li>"
    else:
        todo_items = "\n".join(f"<li>{html.escape(todo)}</li>" for todo in todos)

    return f"""
    <!DOCTYPE html>
    <html>
      <head><title>Todo app</title></head>
      <body>
        <h1>Todo app</h1>
        <img src="/image" alt="Random image" style="max-width: 600px;">
        <form method="post" action="/todos">
          <input type="text" name="todo" maxlength="140" required placeholder="New todo (max 140 characters)">
          <button type="submit">Send</button>
        </form>
        <ul>
          {todo_items}
        </ul>
      </body>
    </html>
    """

@app.post("/todos")
def create_todo(todo: str = Form(...)):
    send_todo(todo)
    return RedirectResponse("/", status_code=303)  

@app.get("/image")
def image(background_tasks: BackgroundTasks):
    age = image_age()
    if age is None:
        fetch_image()
    elif age > MAX_AGE:
        background_tasks.add_task(fetch_image)
    if not os.path.exists(IMAGE_PATH):
        return PlainTextResponse("Image not available", status_code=503)
    return FileResponse(IMAGE_PATH, media_type="image/jpeg", headers={"Cache-Control": "no-store"})

@app.get("/shutdown", response_class=PlainTextResponse)
def shutdown(background_tasks: BackgroundTasks):
    background_tasks.add_task(os._exit, 1)
    return "Shutting down"

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT)