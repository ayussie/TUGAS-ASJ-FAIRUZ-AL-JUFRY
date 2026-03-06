from fastapi import FastAPI, UploadFile, File, Form
import requests

app = FastAPI()

BACKEND_URL = "http://backend:8000"

@app.post("/users")
async def create_user(
    name: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(...)
):

    files = {"photo": (photo.filename, photo.file, photo.content_type)}
    data = {"name": name, "email": email}

    response = requests.post(
        f"{BACKEND_URL}/users",
        files=files,
        data=data
    )

    return response.json()


@app.get("/users")
def get_users():

    response = requests.get(f"{BACKEND_URL}/users")
    return response.json()

@app.get("/users/{id}")
def get_user(id:int):

    response = requests.get(f"{BACKEND_URL}/users/{id}")

    return response.json()

@app.put("/users/{id}")
async def update_user(
    id: int,
    name: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(...)
):

    files = {"photo": (photo.filename, photo.file, photo.content_type)}
    data = {"name": name, "email": email}

    response = requests.put(
        f"{BACKEND_URL}/users/{id}",
        files=files,
        data=data
    )

    return response.json()


@app.delete("/users/{id}")
def delete_user(id: int):

    response = requests.delete(f"{BACKEND_URL}/users/{id}")
    return response.json()
