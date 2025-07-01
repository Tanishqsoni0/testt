from fastapi import APIRouter, HTTPException, Request, Header
from firebase_admin import auth as firebase_auth
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

FIREBASE_API_KEY = os.getenv("VITE_API_KEY")

class LoginData(BaseModel):
    email: str
    password: str

@router.post("/login")
async def login_user(data: LoginData):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
    payload = {
        "email": data.email,
        "password": data.password,
        "returnSecureToken": True
    }

    response = requests.post(url, json=payload)
    res_data = response.json()

    if response.status_code == 200:
        return {
            "message": "Login successful",
            "idToken": res_data["idToken"],
            "email": res_data["email"],
            "localId": res_data["localId"]
        }
    else:
        raise HTTPException(status_code=400, detail=res_data.get("error", {}).get("message", "Login failed"))

@router.get("/me")
async def check_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid token format")

    token = authorization.split(" ")[1]
    try:
        decoded = firebase_auth.verify_id_token(token)
        return {"status": "ok", "uid": decoded["uid"]}
    except Exception:
        raise HTTPException(status_code=401, detail="Token invalid or user deleted")