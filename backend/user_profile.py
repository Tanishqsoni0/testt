from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel 
from firebase_admin import auth as firebase_auth
from firebase_creds import db
from name import validate_name
from age import validate_age
from username import validate_username
from gmail import validate_email


router = APIRouter()

def verify_token(token: str):
    try:
        decoded_token = firebase_auth.verify_id_token(token)
        return decoded_token["uid"]
    except Exception as e:
        print("Token verification failed:", e)
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/profile")
async def get_profile(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid authorization header format")

    token = authorization.split(" ")[1]
    uid = verify_token(token)

    doc_ref = db.collection("users").document(uid)
    doc = doc_ref.get()

    if doc.exists:
        return doc.to_dict()
    else:
        raise HTTPException(status_code=404, detail="Profile not found")

class UpdateFieldRequest(BaseModel):
    field: str
    value: str

@router.patch("/profile")
async def update_profile(
    update: UpdateFieldRequest,
    authorization: str = Header(...)
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid authorization header format")

    token = authorization.split(" ")[1]
    uid = verify_token(token)

    allowed_fields = {"username", "name", "age", "gender", "email", "password", "hobbies", "favshow"}
    
    if update.field not in allowed_fields:
        raise HTTPException(status_code=400, detail="Field not allowed")

    if update.field == "name":
        validate_name(update.value)

    if update.field == "age":
        validate_age(int(update.value))
    
    if update.field == "username":
        validate_username(update.value)
    
    if update.field == "email":
        validate_email(update.value)
        
    try:
        doc_ref = db.collection("users").document(uid)
        doc_ref.update({update.field: update.value})
        return {"success": True, "updated": {update.field: update.value}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {e}")