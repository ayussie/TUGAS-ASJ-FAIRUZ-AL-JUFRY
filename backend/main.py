from fastapi import FastAPI, UploadFile, File, Form
import psycopg2
from minio import Minio
import uuid

app = FastAPI()

import time
import psycopg2

while True:
    try:
        conn = psycopg2.connect(
            host="postgres",
            database="userdb",
            user="admin",
            password="admin123"
        )
        print("PostgreSQL Connected")
        break
    except:
        print("Waiting for PostgreSQL...")
        time.sleep(5)

cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users(
id SERIAL PRIMARY KEY,
name VARCHAR(100),
email VARCHAR(100),
photo TEXT
)
""")

conn.commit()

minioClient = Minio(
    "minio:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

bucket = "photos"

if not minioClient.bucket_exists(bucket):
    minioClient.make_bucket(bucket)


@app.post("/users")
async def create_user(
    name: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(...)
):

    filename = str(uuid.uuid4()) + photo.filename

    minioClient.put_object(
        bucket,
        filename,
        photo.file,
        length=-1,
        part_size=10*1024*1024
    )

    photo_url = f"http://localhost:9000/{bucket}/{filename}"

    cur.execute(
        "INSERT INTO users(name,email,photo) VALUES(%s,%s,%s)",
        (name,email,photo_url)
    )

    conn.commit()

    return {"message": "user created"}

from fastapi import UploadFile, File

@app.get("/users")
def get_users():

    cur.execute("SELECT * FROM users")
    rows = cur.fetchall()

    users = []

    for r in rows:
        users.append({
            "id": r[0],
            "name": r[1],
            "email": r[2],
            "photo": r[3]
        })

    return users

@app.get("/users/{id}")
def get_user(id: int):

    cur.execute("SELECT * FROM users WHERE id=%s", (id,))
    row = cur.fetchone()

    if row is None:
        return {"message": "user tidak ditemukan"}

    user = {
        "id": row[0],
        "nama": row[1],
        "email": row[2],
        "foto": row[3]
    }

    return user

@app.put("/users/{id}")
async def update_user(
    id: int,
    name: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(...)
):

    # ambil foto lama
    cur.execute("SELECT photo FROM users WHERE id=%s", (id,))
    old = cur.fetchone()

    if not old:
        return {"message": "user not found"}

    old_photo = old[0]
    old_filename = old_photo.split("/")[-1]

    # hapus foto lama dari minio
    minioClient.remove_object(bucket, old_filename)

    # upload foto baru
    import uuid
    filename = str(uuid.uuid4()) + photo.filename

    minioClient.put_object(
        bucket,
        filename,
        photo.file,
        length=-1,
        part_size=10*1024*1024
    )

    photo_url = f"http://localhost:9000/{bucket}/{filename}"

    # update database
    cur.execute(
        "UPDATE users SET name=%s, email=%s, photo=%s WHERE id=%s",
        (name, email, photo_url, id)
    )

    conn.commit()

    return {"message": "user updated"}


@app.delete("/users/{id}")
def delete_user(id: int):

    cur.execute("SELECT photo FROM users WHERE id=%s",(id,))
    r = cur.fetchone()

    if r:
        photo_url = r[0]
        filename = photo_url.split("/")[-1]

        minioClient.remove_object(bucket, filename)

        cur.execute("DELETE FROM users WHERE id=%s",(id,))
        conn.commit()

        return {"message":"deleted"}

    return {"message":"user not found"}
