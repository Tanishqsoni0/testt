from fastapi import HTTPException
from firebase_creds import db

def validate_username(username: str) -> str:
    if not username:
        raise ValueError("Username cannot be empty")

    existing = db.collection("users").where("username", "==", username).get()
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")
    return username
